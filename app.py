
# Archivo principal de la aplicación Flask

from flask import Flask, render_template, session, redirect, flash
import logging
import config

# Importar módulos
from database.db import Database
from database.views import crear_vistas
from services.empresa import EmpresaVideojuegos
from auth.routes import auth_bp, init_auth
from store.routes import store_bp, init_store
from ranking.routes import ranking_bp, init_ranking

# Configurar logging
logging.basicConfig(
    filename=config.LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear la aplicación Flask
app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# Inicializar base de datos
db = Database(config.DATABASE_NAME)

# Crear tablas si no existen
db.crear_tablas()
crear_vistas(db)

# Inicializar servicios
empresa = EmpresaVideojuegos(db)

# Inicializar módulos con sus dependencias
init_auth(db)
init_store(empresa, db)
init_ranking(empresa)

# Registrar blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(store_bp)
app.register_blueprint(ranking_bp)


@app.route("/")
def index():
    """Redirige al login o dashboard según sesión"""
    if "usuario_id" in session:
        return redirect("/dashboard")
    return redirect("/login")


@app.route("/dashboard")
def dashboard():
    """Panel principal del usuario"""
    if "usuario_id" not in session:
        return redirect("/login")

    # Obtener información adicional para mostrar
    username = session.get("username", "Usuario")
    rol = session.get("rol", "jugador")

    saldo = None
    nivel = None
    juegos_comprados = 0
    horas_jugadas = 0.0

    if rol == "jugador":
        stats = db.consultar("""
            SELECT j.saldo, j.nivel,
                   COUNT(DISTINCT c.id_compra)   AS juegos_comprados,
                   COALESCE(SUM(s.horas), 0)     AS horas_jugadas
            FROM jugadores j
            LEFT JOIN compras  c ON j.id_jugador = c.id_jugador
            LEFT JOIN sesiones s ON j.id_jugador = s.id_jugador
            WHERE j.id_jugador = ?
            GROUP BY j.id_jugador
        """, (session["usuario_id"],))
        if stats:
            saldo, nivel, juegos_comprados, horas_jugadas = stats[0]

    return render_template("dashboard.html",
                           username=username,
                           rol=rol,
                           saldo=saldo,
                           nivel=nivel,
                           juegos_comprados=juegos_comprados,
                           horas_jugadas=horas_jugadas)


@app.errorhandler(Exception)
def handle_error(e):
    """Manejo global de errores"""
    logger.error(f"Error: {str(e)}")
    flash("Ocurrió un error inesperado", "error")
    return redirect("/dashboard")


# Script para insertar datos de prueba (ejecutar una sola vez)
def insertar_datos_prueba():
    """Inserta datos de ejemplo en la base de datos"""
    from auth.utils import hash_password

    # Verificar si ya hay datos
    usuarios = db.consultar("SELECT COUNT(*) FROM usuarios")
    if usuarios and usuarios[0][0] > 0:
        print("Los datos de prueba ya existen. No se insertaron.")
        return

    print("Insertando datos de prueba...")

    # 1. Usuarios
    db.ejecutar(
        "INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)",
        ("admin", hash_password("admin123"), "admin")
    )
    db.ejecutar(
        "INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)",
        ("player1", hash_password("player123"), "jugador")
    )

    # 2. Jugadores (id_jugador debe coincidir con id_usuario del paso anterior)
    db.ejecutar(
        "INSERT INTO jugadores (id_jugador, nombre, saldo) VALUES (?, ?, ?)",
        (1, "Admin", 100)
    )
    db.ejecutar(
        "INSERT INTO jugadores (id_jugador, nombre, saldo) VALUES (?, ?, ?)",
        (2, "Player One", 50)
    )

    # 3. Videojuegos
    juegos = [
        ("Space Battle", "Acción", 20),
        ("Fantasy Quest", "RPG", 30),
        ("Speed Racer", "Carreras", 25),
        ("Mystery Dungeon", "Aventura", 35),
        ("Puzzle Master", "Puzzle", 15),
    ]

    for nombre, genero, precio in juegos:
        db.ejecutar(
            "INSERT INTO videojuegos (nombre, genero, precio) VALUES (?, ?, ?)",
            (nombre, genero, precio)
        )

    # 4. Compras (ejemplo)
    db.ejecutar(
        "INSERT INTO compras (id_jugador, id_juego, fecha) VALUES (?, ?, datetime('now'))",
        (1, 1)
    )
    db.ejecutar(
        "INSERT INTO compras (id_jugador, id_juego, fecha) VALUES (?, ?, datetime('now'))",
        (1, 2)
    )
    db.ejecutar(
        "INSERT INTO compras (id_jugador, id_juego, fecha) VALUES (?, ?, datetime('now'))",
        (2, 1)
    )

    # 5. Sesiones (para ranking — cada sesión requiere compra previa del mismo juego)
    db.ejecutar(
        "INSERT INTO sesiones (id_jugador, id_juego, horas, fecha) VALUES (?, ?, ?, datetime('now'))",
        (1, 1, 5)
    )
    db.ejecutar(
        "INSERT INTO sesiones (id_jugador, id_juego, horas, fecha) VALUES (?, ?, ?, datetime('now'))",
        (1, 2, 3)
    )
    db.ejecutar(
        "INSERT INTO sesiones (id_jugador, id_juego, horas, fecha) VALUES (?, ?, ?, datetime('now'))",
        (2, 1, 2)
    )

    print("¡Datos de prueba insertados correctamente!")
    print("Usuarios creados:")
    print("  - admin / admin123 (rol: admin)")
    print("  - player1 / player123 (rol: jugador)")


if __name__ == "__main__":
    # Insertar datos de prueba la primera vez
    insertar_datos_prueba()

    # Ejecutar la aplicación
    app.run(debug=True, host="127.0.0.1", port=5000)