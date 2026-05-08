# GameCorp Manager — EmpresaVideojuegos

Plataforma web para la gestión integral de una empresa de videojuegos. Permite administrar el catálogo de juegos, usuarios, compras, sesiones de juego y rankings competitivos.

---

## Tabla de Contenidos

- [Descripción General](#descripción-general)
- [Alcance del Proyecto](#alcance-del-proyecto)
- [Stack Tecnológico](#stack-tecnológico)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Instalación y Configuración](#instalación-y-configuración)
- [Variables de Entorno](#variables-de-entorno)
- [Credenciales de Prueba](#credenciales-de-prueba)
- [Roles y Permisos](#roles-y-permisos)
- [Módulos del Sistema](#módulos-del-sistema)
- [API — Referencia de Rutas](#api--referencia-de-rutas)
- [Base de Datos](#base-de-datos)
- [Despliegue en Producción](#despliegue-en-producción)
- [Tests](#tests)

---

## Descripción General

GameCorp Manager es una aplicación Flask que implementa el flujo completo de negocio de una empresa de videojuegos:

- **Autenticación** con dos roles: `admin` y `jugador`
- **Catálogo** de videojuegos con gestión CRUD para administradores
- **Tienda**: compra de juegos con descuento de saldo en tiempo real
- **Sesiones**: registro de horas jugadas por partida
- **Rankings**: tabla de líderes por horas jugadas (jugadores y juegos)
- **Estadísticas**: gráficas interactivas con Chart.js
- **Exportación**: descarga de rankings en formato CSV
- **Panel de admin**: gestión completa de usuarios, jugadores y saldos

---

## Alcance del Proyecto

✅ Gestión del catálogo de videojuegos
✅ Registro y autenticación de múltiples jugadores
✅ Compra de videojuegos con control de saldo
✅ Simulación de sesiones de juego
✅ Rankings y estadísticas comparativas
✅ Exportación de datos a CSV
✅ Reporte de análisis en Power BI

❌ Partidas gráficas
❌ Comunicación en red mediante sockets
❌ Servidores dedicados
❌ Interfaces gráficas nativas

---

## Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3.x + Flask 2.3.3 |
| Base de datos | SQLite3 (incluido en Python) |
| Templates | Jinja2 (incluido en Flask) |
| Frontend | HTML5 + CSS3 (tema neon oscuro) |
| Gráficas | Chart.js (CDN) |
| Iconos | Font Awesome (CDN) |
| Fuentes | Orbitron + Exo 2 (Google Fonts) |
| Servidor prod. | Gunicorn 21.2.0 |

---

## Estructura del Proyecto

```
EmpresaVideojuegos/
│
├── app.py                      # Punto de entrada — crea la app Flask y registra blueprints
├── config.py                   # Variables de configuración centralizadas
├── requirements.txt            # Dependencias Python
├── Procfile                    # Configuración Gunicorn para Railway/Heroku
│
├── database/
│   ├── db.py                   # Capa de acceso a datos (clase Database)
│   └── views.py                # Creación de vistas SQL de solo lectura
│
├── models/
│   ├── jugador.py              # Clase Jugador con lógica de dominio
│   └── videojuego.py           # Clase Videojuego con lógica de dominio
│
├── services/
│   └── empresa.py              # Capa de servicio — toda la lógica de negocio
│
├── auth/                       # Blueprint: autenticación y gestión de usuarios
│   ├── __init__.py
│   ├── routes.py               # Login, registro, logout, admin de usuarios
│   └── utils.py                # Hash de contraseñas (SHA-256)
│
├── store/                      # Blueprint: catálogo, tienda y sesiones
│   ├── __init__.py
│   └── routes.py               # CRUD juegos, comprar, mis compras, jugar
│
├── ranking/                    # Blueprint: rankings, estadísticas y exportación
│   ├── __init__.py
│   └── routes.py               # Rankings, estadísticas Chart.js, CSV export
│
├── templates/                  # Plantillas Jinja2
│   ├── base.html               # Layout base con navbar y flash messages
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── juegos.html
│   ├── comprar.html
│   ├── compras.html
│   ├── jugar.html
│   ├── ranking.html
│   ├── ranking_juegos.html
│   ├── estadisticas.html
│   ├── admin_usuarios.html
│   ├── admin_juego_form.html
│   ├── admin_participante_form.html
│   └── admin_recargar.html
│
├── static/
│   ├── styles.css              # Hoja de estilos principal (tema neon)
│   └── js/
│       └── utils.js            # Validaciones y utilidades JS del lado cliente
│
├── docs/                       # Documentación técnica
│   ├── ARCHITECTURE.md         # Arquitectura en capas y decisiones de diseño
│   ├── FLOWS.md                # Flujos del sistema en diagramas ASCII
│   ├── DATABASE.md             # Schema, vistas SQL y guía Power BI
│   └── MODULES.md              # Descripción detallada de cada módulo
│
└── tests/
    └── test_empresa.py         # Tests unitarios con pytest + MagicMock
```

---

## Instalación y Configuración

### Requisitos previos

- Python 3.8 o superior
- pip

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/DayvidMonteiro/empresa_video_juego
cd empresa_video_juego

# 2. Crear entorno virtual
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python app.py
```

La aplicación estará disponible en `http://localhost:5000`.

> Al iniciar por primera vez se crean automáticamente las tablas, las vistas SQL y los datos de prueba.

---

## Variables de Entorno

| Variable | Descripción | Valor por defecto |
|----------|-------------|-------------------|
| `SECRET_KEY` | Clave secreta para sesiones Flask | `clave_segura_para_el_curso_gamesdvd` |
| `DATABASE_NAME` | Ruta al archivo SQLite | `gamesdvd.db` |
| `LOG_FILE` | Ruta al archivo de logs | `app.log` |
| `PORT` | Puerto del servidor | `5000` |

Crear un archivo `.env` en la raíz (opcional):

```env
SECRET_KEY=mi_clave_super_secreta
DATABASE_NAME=gamesdvd.db
PORT=8000
```

---

## Credenciales de Prueba

| Usuario | Contraseña | Rol |
|---------|-----------|-----|
| `admin` | `admin123` | Administrador |
| `player1` | `player123` | Jugador |

---

## Roles y Permisos

### Jugador (`jugador`)
- Ver el catálogo de juegos
- Comprar juegos con su saldo
- Registrar sesiones de juego
- Ver su historial de compras
- Consultar rankings y estadísticas

### Administrador (`admin`)
- Todo lo anterior
- Crear, editar y eliminar videojuegos
- Gestionar usuarios (editar, eliminar)
- Recargar saldo de jugadores
- Ver todos los usuarios del sistema

---

## Módulos del Sistema

### `database/db.py` — Capa de Datos

Clase `Database` que encapsula todas las operaciones SQLite:

- `crear_tablas()` — Crea las 5 tablas al iniciar la app
- `ejecutar(query, params)` — INSERT / UPDATE / DELETE con commit automático
- `consultar(query, params)` — SELECT, devuelve lista de tuplas
- `cerrar()` — Cierra la conexión

### `database/views.py` — Vistas SQL

Crea 4 vistas de solo lectura al arrancar la aplicación (útiles para Power BI / análisis):

| Vista | Descripción |
|-------|-------------|
| `vista_jugadores` | Estadísticas agregadas por jugador (juegos, horas, gasto) |
| `vista_videojuegos` | Estadísticas por juego (compradores, horas, ingresos) |
| `vista_sesiones` | Sesiones con nombres de jugador y juego |
| `vista_compras` | Compras con nombres de jugador y juego |

### `models/jugador.py` — Modelo de Dominio

Clase `Jugador` — representa un jugador en memoria:

| Método | Descripción |
|--------|-------------|
| `puede_comprar(precio)` | Verifica si el saldo es suficiente |
| `descontar_saldo(precio)` | Descuenta del saldo si es posible |
| `agregar_juego(juego)` | Añade un juego a la biblioteca |
| `registrar_sesion(juego, horas)` | Registra una sesión de juego |
| `total_horas()` | Suma todas las horas de sesiones |

### `models/videojuego.py` — Modelo de Dominio

Clase `Videojuego` — representa un juego en memoria:

| Método | Descripción |
|--------|-------------|
| `incrementar_ventas()` | Aumenta el contador de ventas |
| `agregar_horas(horas)` | Acumula horas jugadas |

### `services/empresa.py` — Lógica de Negocio

Clase `EmpresaVideojuegos` — núcleo de la aplicación:

| Método | Descripción |
|--------|-------------|
| `comprar_juego(id_jugador, id_juego)` | Valida y procesa la compra de un juego |
| `registrar_sesion(id_jugador, id_juego, horas)` | Valida y registra horas de juego |
| `ranking_jugadores()` | Top jugadores por horas totales |
| `ranking_videojuegos()` | Top juegos por horas totales |
| `historial_compras(id_jugador)` | Compras de un jugador en orden cronológico |
| `juegos_comprados(id_jugador)` | Lista de juegos en la biblioteca del jugador |
| `obtener_saldo(id_jugador)` | Saldo actual del jugador |
| `obtener_todos_los_juegos()` | Catálogo completo de juegos |
| `obtener_jugador(id_jugador)` | Objeto Jugador completo con juegos y sesiones |
| `obtener_videojuego(id_juego)` | Objeto Videojuego completo con estadísticas |
| `actualizar_nivel(id_jugador)` | Recalcula y actualiza el nivel del jugador |

**Reglas de nivel:**
- `amateur` — menos de 20 horas totales
- `normal` — entre 20 y 49 horas
- `expert` — 50 horas o más

---

## API — Referencia de Rutas

### Públicas (sin sesión)

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/login` | Pantalla de inicio de sesión |
| POST | `/login` | Procesar credenciales |
| GET | `/register` | Formulario de registro |
| POST | `/register` | Crear nuevo usuario |

### Autenticadas (cualquier rol)

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Redirige según sesión |
| GET | `/dashboard` | Panel principal |
| GET | `/logout` | Cerrar sesión |
| GET | `/juegos` | Catálogo de juegos |
| GET/POST | `/comprar` | Interfaz de compra |
| GET | `/mis-compras` | Historial de compras |
| GET/POST | `/jugar` | Registrar sesión de juego |
| GET | `/ranking` | Ranking de jugadores |
| GET | `/ranking-juegos` | Ranking de videojuegos |
| GET | `/estadisticas` | Gráficas y estadísticas |
| GET | `/exportar/ranking` | Descargar ranking jugadores (CSV) |
| GET | `/exportar/juegos` | Descargar ranking juegos (CSV) |

### Solo Administrador

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/admin/usuarios` | Gestión de usuarios |
| GET/POST | `/admin/participantes/editar/<id>` | Editar perfil de jugador |
| POST | `/admin/participantes/eliminar/<id>` | Eliminar jugador (cascada) |
| GET/POST | `/admin/juegos/nuevo` | Crear videojuego |
| GET/POST | `/admin/juegos/editar/<id>` | Editar videojuego |
| POST | `/admin/juegos/eliminar/<id>` | Eliminar juego (cascada) |
| GET/POST | `/admin/recargar-saldo` | Recargar saldo de jugador |

---

## Base de Datos

### Diagrama de Entidades

```
usuarios (1) ──────── (1) jugadores
                            │
                ┌───────────┴───────────┐
                │                       │
             compras                 sesiones
                │                       │
                └───────────┬───────────┘
                            │
                       videojuegos
```

### Tablas

#### `usuarios`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id_usuario` | INTEGER PK | Identificador único |
| `username` | TEXT UNIQUE | Nombre de usuario |
| `password` | TEXT | Hash SHA-256 de la contraseña |
| `rol` | TEXT | `admin` o `jugador` |

#### `jugadores`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id_jugador` | INTEGER PK | Igual que `id_usuario` |
| `nombre` | TEXT | Nombre visible en la plataforma |
| `saldo` | REAL | Saldo en euros (defecto: 0) |
| `nivel` | TEXT | `amateur`, `normal` o `expert` |
| `email` | TEXT | Correo electrónico (opcional) |

#### `videojuegos`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id_juego` | INTEGER PK | Identificador único |
| `nombre` | TEXT | Título del juego |
| `genero` | TEXT | Género (Acción, RPG, etc.) |
| `precio` | REAL | Precio en euros |

#### `compras`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id_compra` | INTEGER PK | Identificador de transacción |
| `id_jugador` | INTEGER FK | Referencia a `jugadores` |
| `id_juego` | INTEGER FK | Referencia a `videojuegos` |
| `fecha` | TEXT | Timestamp ISO de la compra |

#### `sesiones`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id_sesion` | INTEGER PK | Identificador de sesión |
| `id_jugador` | INTEGER FK | Referencia a `jugadores` |
| `id_juego` | INTEGER FK | Referencia a `videojuegos` |
| `horas` | REAL | Horas jugadas en la sesión |
| `fecha` | TEXT | Timestamp ISO de la sesión |

### Vistas SQL (solo lectura)

| Vista | Agrega |
|-------|--------|
| `vista_jugadores` | Juegos comprados, horas totales, dinero gastado |
| `vista_videojuegos` | Compradores únicos, horas totales, ingresos |
| `vista_sesiones` | Sesiones con nombres legibles |
| `vista_compras` | Compras con nombres legibles |

---

## Despliegue en Producción

### Railway / Heroku

El proyecto incluye un `Procfile` configurado para Gunicorn:

```
web: gunicorn app:app
```

Variables de entorno requeridas en producción:

```
SECRET_KEY=<clave-aleatoria-segura>
DATABASE_NAME=gamesdvd.db
PORT=<asignado-por-la-plataforma>
```

> **Nota:** SQLite no es recomendable para múltiples workers en producción. Para escalar, migrar a PostgreSQL.

---

## Tests

```bash
# Instalar pytest
pip install pytest

# Ejecutar tests
pytest tests/test_empresa.py -v
```

Los tests actuales cubren:
- Compra duplicada (debe lanzar `ValueError`)
- Compra nueva exitosa (debe devolver `True` y ejecutar 2 queries)

---

## Seguridad — Notas

| Aspecto | Estado actual | Recomendación |
|---------|---------------|---------------|
| Hash de contraseñas | SHA-256 sin salt | Migrar a `bcrypt` o `argon2` |
| Protección CSRF | No implementada | Usar Flask-WTF |
| Autorización | Checks manuales por ruta | Implementar decoradores `@login_required` |
| SQL Injection | Protegido (queries parametrizadas) | ✓ |
| Validación de entrada | Parcial | Añadir validación de formato de email |

---

## Licencia

Proyecto educativo. Uso libre para fines de aprendizaje.
