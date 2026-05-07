# Rutas de rankings

from flask import Blueprint, render_template, session, redirect, flash

ranking_bp = Blueprint("ranking", __name__)

# Variable global para la empresa
empresa = None


def init_ranking(empresa_instance):
    """Inicializa el módulo de ranking"""
    global empresa
    empresa = empresa_instance


@ranking_bp.route("/ranking")
def ranking_jugadores():
    """Ranking de jugadores por horas jugadas (multijugador)"""
    if "usuario_id" not in session:
        return redirect("/login")

    ranking = empresa.ranking_jugadores()
    return render_template("ranking.html", ranking=ranking)


@ranking_bp.route("/ranking-juegos")
def ranking_juegos():
    """Ranking de videojuegos más jugados"""
    if "usuario_id" not in session:
        return redirect("/login")

    ranking = empresa.ranking_videojuegos()
    return render_template("ranking_juegos.html", ranking=ranking)


@ranking_bp.route("/estadisticas")
def estadisticas():
    """Estadísticas con gráficas"""
    if "usuario_id" not in session:
        return redirect("/login")

    # Datos para gráficas
    juegos_populares = empresa.ranking_videojuegos()
    jugadores_top = empresa.ranking_jugadores()

    # Preparar datos para Chart.js
    labels_juegos = [j[0] for j in juegos_populares[:5]]
    datos_juegos = [j[1] for j in juegos_populares[:5]]

    labels_jugadores = [j[0] for j in jugadores_top[:5]]
    datos_jugadores = [j[1] for j in jugadores_top[:5]]

    return render_template("estadisticas.html",
                           labels_juegos=labels_juegos,
                           datos_juegos=datos_juegos,
                           labels_jugadores=labels_jugadores,
                           datos_jugadores=datos_jugadores)

@ranking_bp.route("/exportar/ranking")
def exportar_ranking():
    """Exporta el ranking de jugadores a CSV"""
    if "usuario_id" not in session:
        return redirect("/login")

    import csv
    from io import StringIO
    from flask import Response

    # Obtener los datos del ranking
    ranking = empresa.ranking_jugadores()

    # Crear archivo CSV en memoria
    output = StringIO()
    writer = csv.writer(output)

    # Escribir cabeceras
    writer.writerow(['Posición', 'Jugador', 'Horas Totales'])

    # Escribir datos
    for i, (nombre, horas) in enumerate(ranking, 1):
        writer.writerow([i, nombre, f"{horas:.1f}"])

    # Preparar respuesta
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=ranking_jugadores.csv"}
    )


@ranking_bp.route("/exportar/juegos")
def exportar_ranking_juegos():
    """Exporta el ranking de juegos a CSV"""
    if "usuario_id" not in session:
        return redirect("/login")

    import csv
    from io import StringIO
    from flask import Response

    # Obtener los datos del ranking de juegos
    ranking = empresa.ranking_videojuegos()

    # Crear archivo CSV en memoria
    output = StringIO()
    writer = csv.writer(output)

    # Escribir cabeceras
    writer.writerow(['Posición', 'Videojuego', 'Horas Totales'])

    # Escribir datos
    for i, (nombre, horas) in enumerate(ranking, 1):
        writer.writerow([i, nombre, f"{horas:.1f}"])

    # Preparar respuesta
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=ranking_videojuegos.csv"}
    )