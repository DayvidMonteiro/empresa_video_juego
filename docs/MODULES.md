# Descripción de Módulos — GameCorp Manager

## `config.py`

Centraliza todas las variables de configuración. Lee del entorno con valores por defecto seguros.

```python
SECRET_KEY    = os.environ.get("SECRET_KEY", "...")   # Clave para firmar sesiones
DATABASE_NAME = os.environ.get("DATABASE_NAME", "gamesdvd.db")
LOG_FILE      = os.environ.get("LOG_FILE", "app.log")
```

---

## `app.py` — Punto de Entrada

Responsabilidades:
1. Crear la instancia Flask y configurar `secret_key`
2. Instanciar `Database` y crear tablas + vistas
3. Instanciar `EmpresaVideojuegos`
4. Inyectar dependencias en cada blueprint con `init_*()`
5. Registrar los tres blueprints
6. Definir rutas core: `/` y `/dashboard`
7. Handler global de errores
8. Insertar datos de prueba en la primera ejecución

### Ruta `/dashboard`

La ruta más compleja del core — construye las stats del jugador con una sola query agregada:

```sql
SELECT j.saldo, j.nivel,
       COUNT(DISTINCT c.id_compra) AS juegos_comprados,
       COALESCE(SUM(s.horas), 0)   AS horas_jugadas
FROM jugadores j
LEFT JOIN compras  c ON j.id_jugador = c.id_jugador
LEFT JOIN sesiones s ON j.id_jugador = s.id_jugador
WHERE j.id_jugador = ?
GROUP BY j.id_jugador
```

---

## `database/db.py` — Clase `Database`

Capa de acceso a datos. Encapsula toda comunicación con SQLite.

### Constructor

```python
Database(db_name: str)
```
- Conecta al archivo SQLite en `db_name`
- Almacena `conn` (conexión) y `cursor` (cursor activo)

### `ejecutar(query, params=())`

Para INSERT, UPDATE, DELETE. Hace commit y devuelve `lastrowid`.
Hace rollback y relanza la excepción si falla.

### `consultar(query, params=())`

Para SELECT. Devuelve `list[tuple]` con todos los resultados.
Devuelve `[]` si ocurre un error (no lanza excepción).

### `crear_tablas()`

Ejecuta los 5 `CREATE TABLE IF NOT EXISTS` al arrancar.
El orden no importa porque las FK no están activas en SQLite sin `PRAGMA foreign_keys`.

---

## `database/views.py` — Función `crear_vistas`

Ejecuta 4 `CREATE VIEW IF NOT EXISTS` al arrancar.
Las vistas son calculadas (no materializadas) — siempre reflejan el estado actual.

---

## `models/jugador.py` — Clase `Jugador`

Objeto de dominio puro. No tiene acceso a base de datos.

| Atributo | Tipo | Descripción |
|----------|------|-------------|
| `id_jugador` | int | Identificador |
| `nombre` | str | Nombre visible |
| `saldo` | float | Saldo en euros |
| `juegos_comprados` | list[Videojuego] | Biblioteca del jugador |
| `sesiones` | list[dict] | Historial de sesiones |

### Métodos de Lógica de Dominio

```python
puede_comprar(precio: float) -> bool
    # Retorna True si saldo >= precio

descontar_saldo(precio: float) -> bool
    # Descuenta si puede_comprar, retorna éxito

agregar_juego(juego: Videojuego) -> None
    # Añade a juegos_comprados

registrar_sesion(juego, horas: float) -> None
    # Añade dict a sesiones

total_horas() -> float
    # sum de horas en todas las sesiones
```

---

## `models/videojuego.py` — Clase `Videojuego`

Objeto de dominio puro para videojuegos.

| Atributo | Tipo | Descripción |
|----------|------|-------------|
| `id_juego` | int | Identificador |
| `nombre` | str | Título |
| `genero` | str | Género (Acción, RPG, etc.) |
| `precio` | float | Precio en euros |
| `total_horas_jugadas` | float | Horas totales acumuladas |
| `total_ventas` | int | Número de ventas |

---

## `services/empresa.py` — Clase `EmpresaVideojuegos`

**Núcleo del sistema.** Toda regla de negocio vive aquí.

### Validaciones en `comprar_juego`

1. El jugador debe existir → `ValueError("Jugador no encontrado")`
2. El juego debe existir → `ValueError("Videojuego no encontrado")`
3. No puede ser compra duplicada → `ValueError("Ya tienes este juego...")`
4. Saldo debe cubrir el precio → `ValueError("Saldo insuficiente. Necesitas X €, tienes Y €")`

Si todo pasa: INSERT en `compras` + UPDATE `saldo`.

### Validaciones en `registrar_sesion`

1. `horas > 0` → `ValueError("Las horas deben ser mayores a 0")`
2. El jugador debe tener el juego en `compras` → `ValueError("No tienes este juego...")`

Si todo pasa: INSERT en `sesiones`.

### Lógica de Niveles en `actualizar_nivel`

```
total_horas < 20  ──► "amateur"
20 <= total < 50  ──► "normal"
total >= 50       ──► "expert"
```

---

## `auth/utils.py` — Utilidades de Autenticación

```python
hash_password(password: str) -> str
    # SHA-256 del string codificado en UTF-8
    # No usa salt → solo apto para entornos educativos

verificar_password(password: str, hash_almacenado: str) -> bool
    # Compara hashes — no se usa en el código actual (la comparación
    # se hace directamente en la query SQL de login)
```

---

## `auth/routes.py` — Blueprint `auth`

### Flujo de Login

1. GET: renderiza `login.html`
2. POST: calcula SHA-256 del password, busca en DB, crea sesión si coincide

### Flujo de Registro

1. Valida campos obligatorios, coincidencia de contraseñas, longitud mínima (4 chars)
2. Verifica unicidad de username
3. INSERT en `usuarios` + INSERT en `jugadores` (saldo inicial: 100€)

### Rutas Admin

- `admin_usuarios`: una sola query con 4 JOINs devuelve stats completas de todos los usuarios
- `admin_participante_editar`: edita nombre, email y nivel (enum validado: amateur/normal/expert)
- `admin_participante_eliminar`: borra en cascada manual (sesiones → compras → jugadores → usuarios)

---

## `store/routes.py` — Blueprint `store`

### Rutas Admin

- `admin_juego_nuevo` / `admin_juego_editar`: validación de precio (numérico y > 0)
- `admin_juego_eliminar`: cascada manual (sesiones → compras → videojuegos)
- `admin_recargar_saldo`: validación de rango 1-1000€

### Rutas de Jugador

- `comprar`: muestra catálogo con saldo actual, delega validación a `EmpresaVideojuegos`
- `mis_compras`: llama `empresa.historial_compras()`, renderiza `compras.html`
- `jugar`: valida horas en ruta (0 < horas ≤ 24) antes de llamar al servicio

---

## `ranking/routes.py` — Blueprint `ranking`

- `ranking_jugadores` / `ranking_juegos`: llaman al servicio y renderizan tablas con podio
- `estadisticas`: prepara top-5 de cada ranking como listas para Chart.js
- `exportar_ranking` / `exportar_ranking_juegos`: generan CSV en memoria con `StringIO`

### Formato CSV Exportado

```
Posición,Jugador,Horas Totales
1,Admin,8.0
2,Player One,2.0
```

---

## `static/js/utils.js` — Utilidades Cliente

| Función | Descripción |
|---------|-------------|
| Validación de formularios | Bloquea submit si hay campos requeridos vacíos |
| Filtro de búsqueda | Filtra `.juego-card` y filas `<tr>` por texto en tiempo real |
| Auto-ocultar flash | Los mensajes flash desaparecen tras 5 segundos |
| Spinner de carga | Muestra spinner al hacer submit de formularios |

---

## `templates/base.html` — Layout Base

Todas las páginas extienden `base.html` que provee:

- Navbar con logo, links de navegación y badge de rol/saldo
- Contenedor de flash messages (posición fija, esquina superior derecha)
- CDN de Chart.js y Font Awesome
- Google Fonts (Orbitron + Exo 2)
- Variables CSS y estilos globales

### Bloques Jinja2 disponibles

```html
{% block title %}    <!-- Título de la página -->
{% block content %}  <!-- Contenido principal -->
```
