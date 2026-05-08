# Arquitectura del Sistema — GameCorp Manager

## Visión General

GameCorp Manager sigue una arquitectura **MVC adaptada a Flask** con separación clara de responsabilidades en tres capas:

```
┌─────────────────────────────────────────────────────────┐
│                    CAPA DE PRESENTACIÓN                  │
│         Templates Jinja2 + CSS + JavaScript              │
│  (templates/, static/styles.css, static/js/utils.js)    │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP Request/Response
┌────────────────────────▼────────────────────────────────┐
│                    CAPA DE CONTROL                        │
│               Flask Blueprints (Rutas)                   │
│     auth/routes.py │ store/routes.py │ ranking/routes.py │
│                    app.py (core routes)                   │
└────────────────────────┬────────────────────────────────┘
                         │ Llamadas a servicios
┌────────────────────────▼────────────────────────────────┐
│                  CAPA DE NEGOCIO                          │
│            services/empresa.py                            │
│         models/jugador.py │ models/videojuego.py          │
└────────────────────────┬────────────────────────────────┘
                         │ Queries SQL
┌────────────────────────▼────────────────────────────────┐
│                   CAPA DE DATOS                           │
│              database/db.py (Database)                    │
│              database/views.py (SQL Views)                │
│                    SQLite3 (gamesdvd.db)                  │
└─────────────────────────────────────────────────────────┘
```

---

## Arquitectura de Blueprints

Flask permite dividir la aplicación en módulos independientes llamados **Blueprints**. El proyecto usa tres:

```
app.py
 ├── auth_bp  (prefijo: /)   → auth/routes.py
 ├── store_bp (prefijo: /)   → store/routes.py
 └── ranking_bp (prefijo: /) → ranking/routes.py
```

Cada Blueprint recibe sus dependencias (Database, EmpresaVideojuegos) a través de funciones `init_*()` que inyectan referencias globales al momento de arrancar la aplicación:

```python
# app.py
init_auth(db)
init_store(empresa, db)
init_ranking(empresa)
```

Este patrón evita importaciones circulares y permite testear cada módulo de forma aislada.

---

## Patrón de Inyección de Dependencias

El proyecto no usa un framework de DI, pero implementa inyección manual:

```
Database  ──────────────────────────────────► auth/routes.py
    │                                         store/routes.py
    └──► EmpresaVideojuegos ────────────────► store/routes.py
                                              ranking/routes.py
```

`EmpresaVideojuegos` actúa como **fachada** (Facade pattern) — las rutas nunca acceden directamente a la base de datos salvo en casos de consultas de soporte (admin de usuarios, dashboard stats).

---

## Flujo de una Request Típica

```
1. Cliente envía HTTP Request
         │
2. Flask router → Blueprint route handler
         │
3. Route verifica sesión (session["usuario_id"])
         │
4. Route llama a EmpresaVideojuegos.metodo()
         │
5. EmpresaVideojuegos valida reglas de negocio
         │
6. EmpresaVideojuegos llama a Database.ejecutar() o .consultar()
         │
7. SQLite ejecuta la query
         │
8. Resultado sube por la cadena
         │
9. Route llama render_template() o redirect()
         │
10. Cliente recibe HTTP Response
```

---

## Gestión de Estado de Sesión

Flask usa cookies firmadas con `SECRET_KEY` para mantener la sesión:

```python
session["usuario_id"]  # ID del usuario autenticado
session["rol"]         # "admin" o "jugador"
session["username"]    # Nombre de usuario para display
```

No existe middleware de autorización centralizado — cada ruta verifica la sesión manualmente:

```python
if "usuario_id" not in session:
    return redirect("/login")
if session.get("rol") != "admin":
    flash("Acceso restringido", "error")
    return redirect("/dashboard")
```

---

## Modelo de Datos en Memoria vs. Base de Datos

El proyecto tiene **dos representaciones** de los datos:

| Representación | Clases | Uso |
|----------------|--------|-----|
| En memoria (objetos) | `Jugador`, `Videojuego` | Lógica de dominio pura, sin DB |
| En base de datos (filas) | Tablas SQLite | Persistencia real |

Las clases de modelo **no son ORMs** — no se conectan a la base de datos por sí solas. `EmpresaVideojuegos` hidrata los objetos desde la BD con métodos como `obtener_jugador()` y `obtener_videojuego()`.

---

## Estructura de la Base de Datos

### Diagrama Entidad-Relación

```
┌──────────────┐         ┌──────────────────┐
│   usuarios   │  1   1  │    jugadores     │
│─────────────-│◄───────►│──────────────────│
│ id_usuario   │         │ id_jugador (=id) │
│ username     │         │ nombre           │
│ password     │         │ saldo            │
│ rol          │         │ nivel            │
└──────────────┘         │ email            │
                         └────────┬─────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
          ┌─────────▼──────────┐    ┌──────────▼─────────┐
          │      compras       │    │      sesiones       │
          │────────────────────│    │─────────────────────│
          │ id_compra          │    │ id_sesion           │
          │ id_jugador (FK)    │    │ id_jugador (FK)     │
          │ id_juego (FK)      │    │ id_juego (FK)       │
          │ fecha              │    │ horas               │
          └─────────┬──────────┘    │ fecha               │
                    │               └──────────┬──────────┘
                    │                          │
                    └──────────┬───────────────┘
                               │
                    ┌──────────▼─────────┐
                    │    videojuegos     │
                    │────────────────────│
                    │ id_juego           │
                    │ nombre             │
                    │ genero             │
                    │ precio             │
                    └────────────────────┘
```

### Invariante de Negocio Clave

`compras` actúa como **tabla de autorización**: un jugador solo puede registrar sesiones en juegos que aparecen en su historial de compras. Esta restricción se valida en `EmpresaVideojuegos.registrar_sesion()`.

---

## Vistas SQL para Análisis

Las vistas son calculadas en tiempo de consulta (no materializadas), lo que garantiza datos siempre actualizados:

```sql
-- vista_jugadores: KPIs por jugador
SELECT j.id_jugador, j.nombre, j.saldo, j.nivel,
       COUNT(DISTINCT c.id_juego) AS total_juegos_comprados,
       COALESCE(SUM(s.horas), 0)  AS total_horas_jugadas,
       COALESCE(SUM(v.precio), 0) AS total_gastado
FROM jugadores j
LEFT JOIN compras c      ON j.id_jugador = c.id_jugador
LEFT JOIN sesiones s     ON j.id_jugador = s.id_jugador
LEFT JOIN videojuegos v  ON c.id_juego   = v.id_juego
GROUP BY j.id_jugador
```

Estas vistas pueden conectarse directamente desde **Power BI** usando el archivo `gamesdvd.db`.

---

## Decisiones de Diseño

### SQLite sobre PostgreSQL
- Ventaja: cero configuración, archivo portátil, apto para Railway gratuito
- Desventaja: no apto para múltiples workers Gunicorn (escrituras concurrentes)
- Mitigación: se usa `check_same_thread=False` y commit explícito

### SHA-256 sin salt
- Decisión de simplicidad para entorno educativo
- No debe usarse en producción (vulnerable a rainbow tables)
- Migración recomendada: `bcrypt` o `argon2-cffi`

### Blueprints sin prefijo de URL
- Todos los blueprints usan `url_prefix` vacío para URLs más limpias (`/login`, `/juegos`, etc.)
- Alternativa convencional sería `/auth/login`, `/store/juegos`, etc.

### Globals en Blueprints
- Cada Blueprint usa variables globales `db` y `empresa` inicializadas con `init_*()` en lugar de `app.extensions` o `g`
- Es un patrón no convencional pero funciona para aplicaciones de un solo proceso
