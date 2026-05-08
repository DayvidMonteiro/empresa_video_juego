# Flujos del Sistema — GameCorp Manager

## 1. Flujo de Autenticación

### Login

```
Usuario                    Flask                      Database
  │                          │                            │
  │── GET /login ───────────►│                            │
  │◄── render login.html ────│                            │
  │                          │                            │
  │── POST /login ──────────►│                            │
  │   {username, password}   │── SHA-256(password) ──────►│
  │                          │── SELECT id_usuario, rol  ►│
  │                          │   WHERE username=? AND     │
  │                          │   password=?               │
  │                          │◄── [(id, rol)] ────────────│
  │                          │                            │
  │                    session["usuario_id"] = id         │
  │                    session["rol"] = rol               │
  │                    session["username"] = username      │
  │                          │                            │
  │◄── redirect /dashboard ──│                            │
```

### Registro de Nuevo Usuario

```
Usuario                    Flask                      Database
  │                          │                            │
  │── POST /register ───────►│                            │
  │   {username, password,   │                            │
  │    confirm_password,     │── SELECT id_usuario ──────►│
  │    nombre, email}        │   WHERE username=?         │
  │                          │◄── [] (no existe) ─────────│
  │                          │                            │
  │                          │── INSERT INTO usuarios ───►│
  │                          │   → lastrowid (user_id)   │
  │                          │                            │
  │                          │── INSERT INTO jugadores ──►│
  │                          │   (id=user_id, saldo=100) │
  │                          │                            │
  │◄── redirect /login ──────│                            │
```

---

## 2. Flujo de Compra de Videojuego

```
Jugador                    Flask/Service               Database
  │                          │                            │
  │── GET /comprar ─────────►│                            │
  │                          │── obtener_todos_juegos() ─►│
  │                          │── obtener_saldo(id) ──────►│
  │◄── comprar.html ─────────│                            │
  │   (juegos + saldo)       │                            │
  │                          │                            │
  │── POST /comprar ────────►│                            │
  │   {id_juego}             │                            │
  │                          │── empresa.comprar_juego() ─│
  │                          │   ├── SELECT saldo ───────►│
  │                          │   │◄── saldo actual ───────│
  │                          │   │                        │
  │                          │   ├── SELECT precio ──────►│
  │                          │   │◄── precio del juego ───│
  │                          │   │                        │
  │                          │   ├── SELECT compra ──────►│
  │                          │   │   WHERE jugador+juego  │
  │                          │   │◄── [] (no duplicado) ──│
  │                          │   │                        │
  │                          │   ├── saldo >= precio? ────►│ (validación en memoria)
  │                          │   │                        │
  │                          │   ├── INSERT compras ─────►│
  │                          │   └── UPDATE saldo ────────►│
  │                          │       saldo -= precio      │
  │                          │                            │
  │◄── redirect /dashboard ──│                            │
  │   flash("¡Compra OK!")   │                            │

  Si error (duplicado, saldo insuficiente):
  │◄── flash(error) ─────────│
  │◄── reload /comprar ──────│
```

---

## 3. Flujo de Registro de Sesión de Juego

```
Jugador                    Flask/Service               Database
  │                          │                            │
  │── GET /jugar ───────────►│                            │
  │                          │── juegos_comprados(id) ───►│
  │◄── jugar.html ───────────│                            │
  │   (mis juegos)           │                            │
  │                          │                            │
  │── POST /jugar ──────────►│                            │
  │   {id_juego, horas}      │                            │
  │                          │ Validaciones en ruta:      │
  │                          │ ├── horas > 0 ?            │
  │                          │ └── horas <= 24 ?          │
  │                          │                            │
  │                          │── empresa.registrar_sesion()│
  │                          │   ├── SELECT compra ──────►│
  │                          │   │   (¿tiene el juego?)   │
  │                          │   │◄── [(id_compra)] ──────│
  │                          │   │                        │
  │                          │   └── INSERT sesiones ────►│
  │                          │       {id_jugador, id_juego,│
  │                          │        horas, fecha_now}   │
  │                          │                            │
  │◄── redirect /dashboard ──│                            │
  │   flash("X horas!")      │                            │
```

---

## 4. Flujo de Rankings

```
Usuario                    Flask/Service               Database
  │                          │                            │
  │── GET /ranking ─────────►│                            │
  │                          │── empresa.ranking_jugadores()
  │                          │   SELECT jugadores.nombre, │
  │                          │   SUM(sesiones.horas)     ►│
  │                          │   LEFT JOIN sesiones       │
  │                          │   ORDER BY total_horas DESC│
  │                          │◄──[(nombre, horas), ...] ──│
  │◄── ranking.html ─────────│                            │
  │   (podio + tabla)        │                            │

  │── GET /exportar/ranking ►│                            │
  │                          │── mismo query ────────────►│
  │                          │                            │
  │                          │ Genera CSV en memoria      │
  │                          │ (StringIO + csv.writer)    │
  │◄── ranking_jugadores.csv-│                            │
  │    (attachment download)  │                            │
```

---

## 5. Flujo de Gestión Admin

### Recargar Saldo

```
Admin                      Flask                      Database
  │                          │                            │
  │── GET /admin/recargar ──►│                            │
  │                          │── SELECT jugadores ───────►│
  │◄── admin_recargar.html ──│                            │
  │   (lista jugadores)      │                            │
  │                          │                            │
  │── POST /admin/recargar ─►│                            │
  │   {id_jugador, cantidad} │ ¿1 <= cantidad <= 1000?   │
  │                          │── UPDATE jugadores ────────►│
  │                          │   saldo = saldo + cantidad │
  │◄── redirect (OK) ────────│                            │
```

### Eliminar Jugador (Eliminación en Cascada)

```
Admin                      Flask                      Database
  │                          │                            │
  │── POST /admin/           │                            │
  │   participantes/         │                            │
  │   eliminar/<id> ────────►│                            │
  │                          │── DELETE sesiones ────────►│
  │                          │   WHERE id_jugador=?       │
  │                          │── DELETE compras ──────────►│
  │                          │   WHERE id_jugador=?       │
  │                          │── DELETE jugadores ────────►│
  │                          │   WHERE id_jugador=?       │
  │                          │── DELETE usuarios ─────────►│
  │                          │   WHERE id_usuario=?       │
  │◄── redirect /admin/      │                            │
  │    usuarios ─────────────│                            │
```

---

## 6. Flujo de Progresión de Nivel

El nivel se actualiza manualmente por el administrador o puede ser llamado internamente:

```
Sistema/Admin
    │
    ▼
actualizar_nivel(id_jugador)
    │
    ├── SELECT SUM(horas) FROM sesiones WHERE id_jugador=?
    │
    ├── total_horas < 20  → nivel = "amateur"
    ├── 20 <= total < 50  → nivel = "normal"
    └── total >= 50       → nivel = "expert"
         │
         └── UPDATE jugadores SET nivel = ? WHERE id_jugador = ?
```

---

## 7. Flujo de Estadísticas

```
Usuario                    Flask/Service               Database
  │                          │                            │
  │── GET /estadisticas ────►│                            │
  │                          │── ranking_videojuegos() ──►│
  │                          │── ranking_jugadores() ────►│
  │                          │                            │
  │                          │ Prepara datos Chart.js:    │
  │                          │ labels_juegos = [nombres]  │
  │                          │ datos_juegos = [horas]     │
  │                          │ (top 5 de cada ranking)    │
  │                          │                            │
  │◄── estadisticas.html ────│                            │
  │    Chart.js renderiza    │                            │
  │    en el browser         │                            │
```

---

## 8. Mapa de Navegación de la Interfaz

```
/login ─────────────────────────────────────────► /dashboard
/register ──────────────────────────────────────► /login
                                                      │
                    ┌─────────────────────────────────┤
                    │                                 │
          [Rol: jugador]                       [Rol: admin]
                    │                                 │
         ┌──────────┼──────────┐          ┌───────────┼───────────┐
         │          │          │          │           │           │
      /juegos   /comprar  /mis-compras  /admin/    /admin/    /admin/
         │          │          │       usuarios    juegos/  recargar-saldo
         │          │          │                  nuevo
      /jugar    /ranking  /ranking-juegos
         │          │          │
      /estadisticas │          │
                    │          │
              /exportar/  /exportar/
               ranking     juegos
```

---

## 9. Ciclo de Vida de una Sesión de Usuario

```
Inicio
  │
  ▼
GET /  ──► ¿session["usuario_id"] existe?
            │                    │
           Sí                   No
            │                    │
            ▼                    ▼
       /dashboard           /login
            │                    │
            │           POST /login válido?
            │            │              │
            │           Sí             No
            │            │              │
            │      Crear sesión    Flash error
            │            │              │
            └────────────┘         render login
            │
    Navegar por la app...
            │
    GET /logout
            │
      session.clear()
            │
    redirect /login
            │
          Fin
```
