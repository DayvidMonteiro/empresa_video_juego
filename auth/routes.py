# auth/routes.py
# Rutas de autenticación (login, logout)

from flask import Blueprint, render_template, request, redirect, session, flash
from auth.utils import hash_password

auth_bp = Blueprint("auth", __name__)

# Variable global para la base de datos (se asignará en app.py)
db = None


def init_auth(database):
    """Inicializa el módulo de autenticación con la base de datos"""
    global db
    db = database


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Pantalla de inicio de sesión"""
    # Si ya está logueado, redirigir al dashboard
    if "usuario_id" in session:
        return redirect("/dashboard")

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # Hash de la contraseña ingresada
        password_hashed = hash_password(password)

        # Buscar usuario en la base de datos
        resultado = db.consultar(
            "SELECT id_usuario, rol FROM usuarios WHERE username = ? AND password = ?",
            (username, password_hashed)
        )

        if resultado:
            # Usuario válido - crear sesión
            session["usuario_id"] = resultado[0][0]
            session["rol"] = resultado[0][1]
            session["username"] = username
            flash(f"Bienvenido {username}!", "success")
            return redirect("/dashboard")
        else:
            flash("Usuario o contraseña incorrectos", "error")

    return render_template("login.html")


@auth_bp.route("/admin/usuarios")
def admin_usuarios():
    """Panel de administración: lista todos los usuarios con estadísticas agregadas."""
    if "usuario_id" not in session:
        return redirect("/login")
    if session.get("rol") != "admin":
        flash("Acceso restringido a administradores", "error")
        return redirect("/dashboard")

    usuarios = db.consultar("""
        SELECT u.username, j.nombre, u.rol, j.saldo, j.nivel,
               COUNT(DISTINCT c.id_compra)  AS juegos_comprados,
               COALESCE(SUM(s.horas), 0)    AS horas_jugadas,
               j.email,
               u.id_usuario
        FROM usuarios u
        LEFT JOIN jugadores j  ON u.id_usuario  = j.id_jugador
        LEFT JOIN compras   c  ON j.id_jugador  = c.id_jugador
        LEFT JOIN sesiones  s  ON j.id_jugador  = s.id_jugador
        GROUP BY u.id_usuario
        ORDER BY u.username
    """)
    return render_template("admin_usuarios.html", usuarios=usuarios)


@auth_bp.route("/admin/participantes/editar/<int:id_jugador>", methods=["GET", "POST"])
def admin_participante_editar(id_jugador):
    """Formulario de edición de nombre, email y nivel de un jugador (solo admin)."""
    if "usuario_id" not in session:
        return redirect("/login")
    if session.get("rol") != "admin":
        flash("Acceso restringido a administradores", "error")
        return redirect("/dashboard")

    jugador = db.consultar(
        "SELECT id_jugador, nombre, email, nivel FROM jugadores WHERE id_jugador = ?",
        (id_jugador,)
    )
    if not jugador:
        flash("Participante no encontrado", "error")
        return redirect("/admin/usuarios")

    jugador = jugador[0]

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email  = request.form.get("email", "").strip()
        nivel  = request.form.get("nivel", "").strip()

        if not nombre or not email or nivel not in ("amateur", "normal", "expert"):
            flash("Todos los campos son obligatorios y el nivel debe ser válido", "error")
            return render_template("admin_participante_form.html", jugador=jugador)

        db.ejecutar(
            "UPDATE jugadores SET nombre = ?, email = ?, nivel = ? WHERE id_jugador = ?",
            (nombre, email, nivel, id_jugador)
        )
        flash("Participante actualizado correctamente", "success")
        return redirect("/admin/usuarios")

    return render_template("admin_participante_form.html", jugador=jugador)


@auth_bp.route("/admin/participantes/eliminar/<int:id_jugador>", methods=["POST"])
def admin_participante_eliminar(id_jugador):
    """Elimina un jugador y todos sus datos asociados en cascada (solo admin)."""
    if "usuario_id" not in session:
        return redirect("/login")
    if session.get("rol") != "admin":
        flash("Acceso restringido a administradores", "error")
        return redirect("/dashboard")

    db.ejecutar("DELETE FROM sesiones WHERE id_jugador = ?", (id_jugador,))
    db.ejecutar("DELETE FROM compras  WHERE id_jugador = ?", (id_jugador,))
    db.ejecutar("DELETE FROM jugadores WHERE id_jugador = ?", (id_jugador,))
    db.ejecutar("DELETE FROM usuarios  WHERE id_usuario = ?", (id_jugador,))

    flash("Participante eliminado correctamente", "success")
    return redirect("/admin/usuarios")


@auth_bp.route("/logout")
def logout():
    """Cerrar sesión"""
    session.clear()
    flash("Sesión cerrada correctamente", "info")
    return redirect("/login")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Registro de nuevos usuarios"""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        nombre = request.form.get("nombre", "")
        email = request.form.get("email", "").strip()

        # Validaciones
        if not username or not password or not email:
            flash("Todos los campos son obligatorios", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Las contraseñas no coinciden", "error")
            return render_template("register.html")

        if len(password) < 4:
            flash("La contraseña debe tener al menos 4 caracteres", "error")
            return render_template("register.html")

        # Verificar si el usuario ya existe
        existe = db.consultar(
            "SELECT id_usuario FROM usuarios WHERE username = ?",
            (username,)
        )

        if existe:
            flash("El nombre de usuario ya existe", "error")
            return render_template("register.html")

        # Crear usuario
        password_hashed = hash_password(password)
        user_id = db.ejecutar(
            "INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)",
            (username, password_hashed, "jugador")
        )

        # Crear perfil de jugador asociado
        db.ejecutar(
            "INSERT INTO jugadores (id_jugador, nombre, saldo, email) VALUES (?, ?, ?, ?)",
            (user_id, nombre, 100, email)
        )

        flash("¡Registro exitoso! Ahora puedes iniciar sesión", "success")
        return redirect("/login")

    return render_template("register.html")