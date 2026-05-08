def crear_vistas(db):
    """
    Crea las vistas SQL de solo lectura en la base de datos.

    Las vistas agrupan y enriquecen los datos de las tablas principales
    para facilitar reportes, exportaciones y conexiones desde herramientas
    de análisis como Power BI.

    Vistas creadas:
        - vista_jugadores:  KPIs por jugador (juegos, horas, gasto total)
        - vista_videojuegos: KPIs por juego (compradores, horas, ingresos)
        - vista_sesiones:   Sesiones con nombres de jugador y juego
        - vista_compras:    Compras con nombres de jugador y juego

    Args:
        db (Database): Instancia de la clase Database con conexión activa.
    """
    vistas = [
        """
        CREATE VIEW IF NOT EXISTS vista_jugadores AS
        SELECT j.id_jugador, j.nombre, j.saldo, j.nivel,
               COUNT(DISTINCT c.id_juego)      AS total_juegos_comprados,
               COALESCE(SUM(s.horas), 0)       AS total_horas_jugadas,
               COALESCE(SUM(v.precio), 0)      AS total_gastado
        FROM jugadores j
        LEFT JOIN compras  c ON j.id_jugador = c.id_jugador
        LEFT JOIN sesiones s ON j.id_jugador = s.id_jugador
        LEFT JOIN videojuegos v ON c.id_juego = v.id_juego
        GROUP BY j.id_jugador
        """,
        """
        CREATE VIEW IF NOT EXISTS vista_videojuegos AS
        SELECT v.id_juego, v.nombre, v.genero, v.precio,
               COUNT(DISTINCT c.id_jugador)    AS total_compradores,
               COALESCE(SUM(s.horas), 0)       AS total_horas,
               COUNT(DISTINCT c.id_compra) * v.precio AS ingresos
        FROM videojuegos v
        LEFT JOIN compras  c ON v.id_juego = c.id_juego
        LEFT JOIN sesiones s ON v.id_juego = s.id_juego
        GROUP BY v.id_juego
        """,
        """
        CREATE VIEW IF NOT EXISTS vista_sesiones AS
        SELECT s.id_sesion, j.nombre AS jugador, v.nombre AS videojuego,
               s.horas, s.fecha
        FROM sesiones s
        JOIN jugadores    j ON s.id_jugador = j.id_jugador
        JOIN videojuegos  v ON s.id_juego   = v.id_juego
        ORDER BY s.fecha DESC
        """,
        """
        CREATE VIEW IF NOT EXISTS vista_compras AS
        SELECT c.id_compra, j.nombre AS jugador, v.nombre AS videojuego,
               v.precio, c.fecha
        FROM compras c
        JOIN jugadores   j ON c.id_jugador = j.id_jugador
        JOIN videojuegos v ON c.id_juego   = v.id_juego
        ORDER BY c.fecha DESC
        """,
    ]

    for vista in vistas:
        db.ejecutar(vista)
