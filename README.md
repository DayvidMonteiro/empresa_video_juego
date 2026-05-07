# GameCorp Manager

> Sistema de gestión para una empresa de videojuegos desarrollado en Python + Flask + SQLite

---

## Descripción

**GameCorp Manager** es un sistema de gestión administrativo y estadístico para una empresa de videojuegos. Permite gestionar un catálogo de juegos, registrar jugadores, simular compras y sesiones de juego, y generar estadísticas y rankings comparativos entre jugadores.

El proyecto simula un entorno multijugador desde el punto de vista administrativo, permitiendo que varios jugadores interactúen con los mismos videojuegos y comparen su rendimiento, sin implementar comunicación en red en tiempo real.

---

## Alcance del proyecto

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

## Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python 3 | Lenguaje principal |
| Flask 2.3.3 | Framework web |
| SQLite | Base de datos persistente |
| Jinja2 | Templates HTML |
| SHA-256 | Hash de contraseñas |
| Chart.js | Gráficas en el navegador |
| Font Awesome | Iconografía |
| Power BI Desktop | Reporte de análisis |

---

## Estructura del proyecto

```
EmpresaVideojuegos/
│
├── app.py                  # Aplicación principal Flask
├── config.py               # Configuración centralizada
├── requirements.txt        # Dependencias del proyecto
├── FRONTEND_RULES.md       # Guía de diseño frontend
├── GameCorp_Theme.json     # Tema Power BI
├── GameCorp_Report.pbix    # Reporte Power BI
│
├── database/
│   ├── db.py               # Clase Database (SQLite)
│   └── views.py            # Vistas SQL para Power BI
│
├── models/
│   ├── jugador.py          # Clase Jugador (POO)
│   └── videojuego.py       # Clase Videojuego (POO)
│
├── services/
│   └── empresa.py          # Lógica de negocio principal
│
├── auth/
│   ├── routes.py           # Rutas de autenticación
│   ├── utils.py            # Utilidades (hash contraseñas)
│   └── __init__.py
│
├── store/
│   ├── routes.py           # Rutas de tienda y compras
│   └── __init__.py
│
├── ranking/
│   ├── routes.py           # Rutas de rankings y estadísticas
│   └── __init__.py
│
├── templates/              # Templates HTML (Jinja2)
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── juegos.html
│   ├── comprar.html
│   ├── jugar.html
│   ├── compras.html
│   ├── ranking.html
│   ├── ranking_juegos.html
│   ├── estadisticas.html
│   └── admin_recargar.html
│
├── static/
│   ├── styles.css          # Estilos globales
│   └── js/
│       └── utils.js        # Utilidades JavaScript
│
└── logs/
    └── app.log             # Logs de la aplicación
```

---

##  Modelo de base de datos

```
usuarios          jugadores         videojuegos
─────────         ─────────         ───────────
id_usuario   →   id_jugador         id_juego
username          nombre             nombre
password          saldo              genero
rol               nivel              precio
                  email

compras                    sesiones
───────                    ────────
id_compra                  id_sesion
id_jugador ──→ jugadores   id_jugador ──→ jugadores
id_juego   ──→ videojuegos id_juego   ──→ videojuegos
fecha                      horas
                           fecha
```

---

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/EmpresaVideojuegos.git
cd EmpresaVideojuegos
```

### 2. Crear y activar el entorno virtual

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac/Linux
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Ejecutar la aplicación

```bash
python app.py
```

### 5. Abrir en el navegador

```
http://127.0.0.1:5000
```

---

## Usuarios de prueba

| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `admin123` | Administrador |
| `player1` | `player123` | Jugador |

---

## Rutas principales

| Ruta | Descripción | Acceso |
|---|---|---|
| `/login` | Inicio de sesión | Público |
| `/register` | Registro de usuario | Público |
| `/dashboard` | Panel principal | Autenticado |
| `/juegos` | Catálogo de juegos | Autenticado |
| `/comprar` | Tienda de juegos | Jugador |
| `/jugar` | Registrar sesión | Jugador |
| `/mis-compras` | Historial de compras | Jugador |
| `/ranking` | Ranking de jugadores | Autenticado |
| `/ranking-juegos` | Ranking de juegos | Autenticado |
| `/estadisticas` | Estadísticas y gráficas | Autenticado |
| `/exportar/ranking` | Exportar ranking CSV | Autenticado |
| `/exportar/juegos` | Exportar juegos CSV | Autenticado |
| `/admin/recargar-saldo` | Recargar saldo jugador | Admin |
| `/admin/juegos/nuevo` | Añadir videojuego | Admin |
| `/admin/usuarios` | Gestión de usuarios | Admin |

---

## Vistas SQL para Power BI

El proyecto genera automáticamente 4 vistas SQL en la base de datos al arrancar:

| Vista | Descripción |
|---|---|
| `vista_jugadores` | Jugadores con estadísticas completas |
| `vista_videojuegos` | Juegos con ventas y horas jugadas |
| `vista_sesiones` | Sesiones con nombres de jugador y juego |
| `vista_compras` | Compras con nombres y precios |

Para conectar Power BI con la base de datos, instala el driver ODBC SQLite desde:  
**http://www.ch-werner.de/sqliteodbc/**

---

## Arquitectura y POO

El proyecto aplica **Programación Orientada a Objetos** con tres capas:

**Modelos** — representan las entidades del dominio:
- `Jugador`: gestiona saldo, juegos comprados y sesiones
- `Videojuego`: gestiona ventas y horas jugadas

**Servicios** — contienen la lógica de negocio:
- `EmpresaVideojuegos`: compras, sesiones, rankings, niveles

**Base de datos** — capa de acceso a datos:
- `Database`: ejecutar consultas, crear tablas, gestionar conexión SQLite

---

## Seguridad

- Contraseñas hasheadas con **SHA-256**
- Sesiones gestionadas con **Flask session**
- Rutas protegidas por rol (`admin` / `jugador`)
- Validación de formularios en servidor y cliente

---

## Sistema de niveles

Los jugadores suben de nivel automáticamente según sus horas jugadas:

| Nivel | Horas requeridas |
|---|---|
| Amateur | 0 — 19 horas |
| Normal | 20 — 49 horas |
| Expert | 50+ horas |

---

## Autor

**Dayvid Monteiro**  
Proyecto de curso — Desarrollo de sistemas de gestión con Python  

---

## Licencia

Este proyecto ha sido desarrollado con fines académicos.
