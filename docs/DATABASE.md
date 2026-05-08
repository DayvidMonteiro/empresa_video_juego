# Base de Datos — GameCorp Manager

## Motor y Configuración

- **Motor:** SQLite 3 (incluido en Python stdlib)
- **Archivo:** `gamesdvd.db` (configurable con `DATABASE_NAME`)
- **Conexión:** `check_same_thread=False` — una conexión compartida por toda la app
- **Transacciones:** commit explícito tras cada INSERT/UPDATE/DELETE

---

## Esquema Completo

### Tabla `usuarios`

Almacena credenciales de acceso. Es la tabla raíz de identidad.

```sql
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT UNIQUE NOT NULL,
    password   TEXT NOT NULL,          -- SHA-256 hash
    rol        TEXT NOT NULL           -- 'admin' | 'jugador'
);
```

### Tabla `jugadores`

Perfil de juego asociado 1:1 con `usuarios`. Solo existe para usuarios con `rol = 'jugador'` y para el admin (creado por el seed).

```sql
CREATE TABLE IF NOT EXISTS jugadores (
    id_jugador INTEGER PRIMARY KEY,    -- mismo valor que usuarios.id_usuario
    nombre     TEXT NOT NULL,
    saldo      REAL DEFAULT 0,
    nivel      TEXT DEFAULT 'normal',  -- 'amateur' | 'normal' | 'expert'
    email      TEXT
);
```

### Tabla `videojuegos`

Catálogo de juegos disponibles en la plataforma.

```sql
CREATE TABLE IF NOT EXISTS videojuegos (
    id_juego INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre   TEXT NOT NULL,
    genero   TEXT,
    precio   REAL DEFAULT 0
);
```

### Tabla `compras`

Registro de transacciones de compra. Una fila = un juego comprado por un jugador.

```sql
CREATE TABLE IF NOT EXISTS compras (
    id_compra  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_jugador INTEGER,
    id_juego   INTEGER,
    fecha      TEXT,                   -- 'YYYY-MM-DD HH:MM:SS'
    FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador),
    FOREIGN KEY (id_juego)   REFERENCES videojuegos(id_juego)
);
```

> **Invariante:** Un jugador no puede comprar el mismo juego dos veces. Esta unicidad se valida en `EmpresaVideojuegos.comprar_juego()`, no mediante constraint de base de datos.

### Tabla `sesiones`

Registro de tiempo jugado. Un jugador puede tener múltiples sesiones del mismo juego.

```sql
CREATE TABLE IF NOT EXISTS sesiones (
    id_sesion  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_jugador INTEGER,
    id_juego   INTEGER,
    horas      REAL,
    fecha      TEXT,                   -- 'YYYY-MM-DD HH:MM:SS'
    FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador),
    FOREIGN KEY (id_juego)   REFERENCES videojuegos(id_juego)
);
```

> **Prerrequisito:** Para registrar una sesión el jugador debe tener el juego en `compras`. Validado en `EmpresaVideojuegos.registrar_sesion()`.

---

## Vistas SQL

Las vistas se crean al arrancar la app (`database/views.py`). Son de solo lectura y se recalculan en cada consulta.

### `vista_jugadores`

KPIs agregados por jugador. Útil para reportes y Power BI.

```sql
CREATE VIEW IF NOT EXISTS vista_jugadores AS
SELECT j.id_jugador,
       j.nombre,
       j.saldo,
       j.nivel,
       COUNT(DISTINCT c.id_juego)     AS total_juegos_comprados,
       COALESCE(SUM(s.horas), 0)      AS total_horas_jugadas,
       COALESCE(SUM(v.precio), 0)     AS total_gastado
FROM jugadores j
LEFT JOIN compras     c ON j.id_jugador = c.id_jugador
LEFT JOIN sesiones    s ON j.id_jugador = s.id_jugador
LEFT JOIN videojuegos v ON c.id_juego   = v.id_juego
GROUP BY j.id_jugador;
```

### `vista_videojuegos`

KPIs agregados por videojuego.

```sql
CREATE VIEW IF NOT EXISTS vista_videojuegos AS
SELECT v.id_juego,
       v.nombre,
       v.genero,
       v.precio,
       COUNT(DISTINCT c.id_jugador)           AS total_compradores,
       COALESCE(SUM(s.horas), 0)              AS total_horas,
       COUNT(DISTINCT c.id_compra) * v.precio AS ingresos
FROM videojuegos v
LEFT JOIN compras  c ON v.id_juego = c.id_juego
LEFT JOIN sesiones s ON v.id_juego = s.id_juego
GROUP BY v.id_juego;
```

### `vista_sesiones`

Sesiones con nombres legibles (sin necesidad de JOINs desde el cliente).

```sql
CREATE VIEW IF NOT EXISTS vista_sesiones AS
SELECT s.id_sesion,
       j.nombre AS jugador,
       v.nombre AS videojuego,
       s.horas,
       s.fecha
FROM sesiones s
JOIN jugadores   j ON s.id_jugador = j.id_jugador
JOIN videojuegos v ON s.id_juego   = v.id_juego
ORDER BY s.fecha DESC;
```

### `vista_compras`

Compras con nombres legibles.

```sql
CREATE VIEW IF NOT EXISTS vista_compras AS
SELECT c.id_compra,
       j.nombre AS jugador,
       v.nombre AS videojuego,
       v.precio,
       c.fecha
FROM compras c
JOIN jugadores   j ON c.id_jugador = j.id_jugador
JOIN videojuegos v ON c.id_juego   = v.id_juego
ORDER BY c.fecha DESC;
```

---

## Queries Críticas del Sistema

### Ranking de Jugadores

```sql
SELECT jugadores.nombre,
       COALESCE(SUM(sesiones.horas), 0) AS total_horas
FROM jugadores
LEFT JOIN sesiones ON jugadores.id_jugador = sesiones.id_jugador
GROUP BY jugadores.id_jugador
ORDER BY total_horas DESC;
```

### Dashboard — Stats del Jugador

```sql
SELECT j.saldo,
       j.nivel,
       COUNT(DISTINCT c.id_compra)  AS juegos_comprados,
       COALESCE(SUM(s.horas), 0)    AS horas_jugadas
FROM jugadores j
LEFT JOIN compras  c ON j.id_jugador = c.id_jugador
LEFT JOIN sesiones s ON j.id_jugador = s.id_jugador
WHERE j.id_jugador = ?
GROUP BY j.id_jugador;
```

### Panel Admin — Todos los Usuarios

```sql
SELECT u.username, j.nombre, u.rol, j.saldo, j.nivel,
       COUNT(DISTINCT c.id_compra)  AS juegos_comprados,
       COALESCE(SUM(s.horas), 0)    AS horas_jugadas,
       j.email,
       u.id_usuario
FROM usuarios u
LEFT JOIN jugadores j ON u.id_usuario = j.id_jugador
LEFT JOIN compras   c ON j.id_jugador = c.id_jugador
LEFT JOIN sesiones  s ON j.id_jugador = s.id_jugador
GROUP BY u.id_usuario
ORDER BY u.username;
```

---

## Operaciones de Eliminación en Cascada

SQLite tiene FOREIGN KEY constraints declaradas pero no activadas por defecto (`PRAGMA foreign_keys = ON` no se llama). Por eso el código elimina manualmente en el orden correcto:

### Eliminar un Jugador

```python
db.ejecutar("DELETE FROM sesiones WHERE id_jugador = ?", (id,))
db.ejecutar("DELETE FROM compras  WHERE id_jugador = ?", (id,))
db.ejecutar("DELETE FROM jugadores WHERE id_jugador = ?", (id,))
db.ejecutar("DELETE FROM usuarios  WHERE id_usuario = ?", (id,))
```

### Eliminar un Videojuego

```python
db.ejecutar("DELETE FROM sesiones    WHERE id_juego = ?", (id,))
db.ejecutar("DELETE FROM compras     WHERE id_juego = ?", (id,))
db.ejecutar("DELETE FROM videojuegos WHERE id_juego = ?", (id,))
```

---

## Datos de Seed (Iniciales)

Al iniciar la app por primera vez se insertan automáticamente:

| Tabla | Datos |
|-------|-------|
| `usuarios` | admin (admin123), player1 (player123) |
| `jugadores` | Admin (saldo 100€), Player One (saldo 50€) |
| `videojuegos` | Space Battle 20€, Fantasy Quest 30€, Speed Racer 25€, Mystery Dungeon 35€, Puzzle Master 15€ |
| `compras` | Admin compró juegos 1 y 2; Player One compró juego 1 |
| `sesiones` | Admin: 5h juego 1, 3h juego 2; Player One: 2h juego 1 |

---

## Conexión desde Power BI

1. Abrir Power BI Desktop
2. Obtener datos → Base de datos SQLite (o ODBC)
3. Seleccionar `gamesdvd.db`
4. Importar las vistas: `vista_jugadores`, `vista_videojuegos`, `vista_sesiones`, `vista_compras`

Las vistas ya incluyen los JOINs y agregaciones necesarios para dashboards de análisis.
