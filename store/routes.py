# Rutas de tienda (juegos, comprar, historial, jugar)

from flask import Blueprint, render_template, request, redirect, session, flash
from services.empresa import EmpresaVideojuegos

store_bp = Blueprint("store", __name__)

# Variables globales
empresa = None
db = None


def init_store(empresa_instance, database):
    """Inicializa el módulo de tienda"""
    global empresa, db
    empresa = empresa_instance
    db = database


@store_bp.route("/admin/juegos/nuevo", methods=["GET", "POST"])
def admin_juego_nuevo():
    """Formulario para crear un nuevo videojuego en el catálogo (solo admin)."""
    if "usuario_id" not in session:
        return redirect("/login")
    if session.get("rol") != "admin":
        flash("Acceso restringido a administradores", "error")
        return redirect("/dashboard")

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        genero = request.form.get("genero", "").strip()
        precio = request.form.get("precio", "").strip()

        if not nombre or not genero or not precio:
            flash("Todos los campos son obligatorios", "error")
            return render_template("admin_juego_form.html", juego=None)

        try:
            precio = float(precio)
            if precio <= 0:
                flash("El precio debe ser mayor a 0", "error")
                return render_template("admin_juego_form.html", juego=None)
        except ValueError:
            flash("El precio debe ser un número válido", "error")
            return render_template("admin_juego_form.html", juego=None)

        db.ejecutar(
            "INSERT INTO videojuegos (nombre, genero, precio) VALUES (?, ?, ?)",
            (nombre, genero, precio)
        )
        flash(f"Juego '{nombre}' creado correctamente", "success")
        return redirect("/juegos")

    return render_template("admin_juego_form.html", juego=None)


@store_bp.route("/admin/juegos/editar/<int:id_juego>", methods=["GET", "POST"])
def admin_juego_editar(id_juego):
    """Formulario para editar nombre, género y precio de un juego existente (solo admin)."""
    if "usuario_id" not in session:
        return redirect("/login")
    if session.get("rol") != "admin":
        flash("Acceso restringido a administradores", "error")
        return redirect("/dashboard")

    juego = db.consultar(
        "SELECT id_juego, nombre, genero, precio FROM videojuegos WHERE id_juego = ?",
        (id_juego,)
    )
    if not juego:
        flash("Juego no encontrado", "error")
        return redirect("/juegos")

    juego = juego[0]

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        genero = request.form.get("genero", "").strip()
        precio = request.form.get("precio", "").strip()

        if not nombre or not genero or not precio:
            flash("Todos los campos son obligatorios", "error")
            return render_template("admin_juego_form.html", juego=juego)

        try:
            precio = float(precio)
            if precio <= 0:
                flash("El precio debe ser mayor a 0", "error")
                return render_template("admin_juego_form.html", juego=juego)
        except ValueError:
            flash("El precio debe ser un número válido", "error")
            return render_template("admin_juego_form.html", juego=juego)

        db.ejecutar(
            "UPDATE videojuegos SET nombre = ?, genero = ?, precio = ? WHERE id_juego = ?",
            (nombre, genero, precio, id_juego)
        )
        flash(f"Juego '{nombre}' actualizado correctamente", "success")
        return redirect("/juegos")

    return render_template("admin_juego_form.html", juego=juego)


@store_bp.route("/admin/juegos/eliminar/<int:id_juego>", methods=["POST"])
def admin_juego_eliminar(id_juego):
    """Elimina un juego y sus sesiones y compras asociadas en cascada (solo admin)."""
    if "usuario_id" not in session:
        return redirect("/login")
    if session.get("rol") != "admin":
        flash("Acceso restringido a administradores", "error")
        return redirect("/dashboard")

    db.ejecutar("DELETE FROM sesiones    WHERE id_juego = ?", (id_juego,))
    db.ejecutar("DELETE FROM compras     WHERE id_juego = ?", (id_juego,))
    db.ejecutar("DELETE FROM videojuegos WHERE id_juego = ?", (id_juego,))

    flash("Juego eliminado correctamente", "success")
    return redirect("/juegos")


@store_bp.route("/admin/recargar-saldo", methods=["GET", "POST"])
def admin_recargar_saldo():
    """Permite al admin añadir créditos (1-1000 €) al saldo de cualquier jugador."""
    if "usuario_id" not in session:
        return redirect("/login")
    if session.get("rol") != "admin":
        flash("Acceso restringido a administradores", "error")
        return redirect("/dashboard")

    jugadores = db.consultar("SELECT id_jugador, nombre, saldo FROM jugadores")

    if request.method == "POST":
        id_jugador = request.form.get("id_jugador")
        cantidad = request.form.get("cantidad")

        try:
            cantidad = float(cantidad)
            if cantidad < 1 or cantidad > 1000:
                flash("La cantidad debe estar entre 1 y 1000 €", "error")
            else:
                db.ejecutar(
                    "UPDATE jugadores SET saldo = saldo + ? WHERE id_jugador = ?",
                    (cantidad, id_jugador)
                )
                flash("Saldo recargado correctamente", "success")
                return redirect("/admin/recargar-saldo")
        except (ValueError, TypeError):
            flash("Cantidad inválida", "error")

    return render_template("admin_recargar.html", jugadores=jugadores)


@store_bp.route("/juegos")
def juegos():
    """Lista todos los videojuegos (catálogo)"""
    if "usuario_id" not in session:
        return redirect("/login")
    juegos = empresa.obtener_todos_los_juegos()
    return render_template("juegos.html", juegos=juegos)


@store_bp.route("/comprar", methods=["GET", "POST"])
def comprar():
    """Comprar videojuegos"""
    if "usuario_id" not in session:
        return redirect("/login")

    # Obtener el id_jugador asociado al usuario
    jugador_result = db.consultar(
        "SELECT id_jugador FROM jugadores WHERE id_jugador = ?",
        (session["usuario_id"],)
    )

    if not jugador_result:
        flash("Perfil de jugador no encontrado", "error")
        return redirect("/dashboard")

    id_jugador = jugador_result[0][0]
    juegos = empresa.obtener_todos_los_juegos()
    saldo = empresa.obtener_saldo(id_jugador)

    if request.method == "POST":
        id_juego = request.form.get("id_juego")

        try:
            empresa.comprar_juego(id_jugador, id_juego)
            flash("¡Compra realizada con éxito!", "success")
            return redirect("/dashboard")
        except ValueError as e:
            flash(str(e), "error")

    return render_template("comprar.html", juegos=juegos, saldo=saldo)


@store_bp.route("/mis-compras")
def mis_compras():
    """Historial de compras del jugador"""
    if "usuario_id" not in session:
        return redirect("/login")

    compras = empresa.historial_compras(session["usuario_id"])
    return render_template("compras.html", compras=compras)


@store_bp.route("/jugar", methods=["GET", "POST"])
def jugar():
    """Permite al jugador registrar horas de una sesión en un juego de su biblioteca."""
    if "usuario_id" not in session:
        return redirect("/login")

    id_jugador = session["usuario_id"]
    juegos_comprados = empresa.juegos_comprados(id_jugador)

    if request.method == "POST":
        id_juego = request.form.get("id_juego")
        horas = request.form.get("horas", "0")

        # Validaciones mejoradas
        if not id_juego:
            flash("Debes seleccionar un juego", "error")
            return redirect("/jugar")

        try:
            horas = float(horas)
            if horas <= 0:
                flash("Las horas deben ser mayores a 0", "error")
                return redirect("/jugar")
            if horas > 24:
                flash("No puedes registrar más de 24 horas en una sesión", "error")
                return redirect("/jugar")
        except ValueError:
            flash("Las horas deben ser un número válido", "error")
            return redirect("/jugar")

        try:
            empresa.registrar_sesion(id_jugador, id_juego, horas)
            flash(f"¡Registradas {horas} horas de juego!", "success")
            return redirect("/dashboard")
        except ValueError as e:
            flash(str(e), "error")

    return render_template("jugar.html", juegos=juegos_comprados)

