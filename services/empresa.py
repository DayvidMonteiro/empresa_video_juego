# Lógica de negocio de la empresa de videojuegos

from datetime import datetime
from models.jugador import Jugador
from models.videojuego import Videojuego


class EmpresaVideojuegos:
    def __init__(self, db):
        """Inicializa la empresa con la conexión a la base de datos"""
        self.db = db

    def comprar_juego(self, id_jugador, id_juego):
        """
        Permite a un jugador comprar un videojuego.
        Verifica saldo suficiente y actualiza la base de datos.
        """
        # Obtener saldo del jugador
        saldo_result = self.db.consultar(
            "SELECT saldo FROM jugadores WHERE id_jugador = ?",
            (id_jugador,)
        )

        if not saldo_result:
            raise ValueError("Jugador no encontrado")

        saldo = saldo_result[0][0]

        # Obtener precio del juego
        precio_result = self.db.consultar(
            "SELECT precio FROM videojuegos WHERE id_juego = ?",
            (id_juego,)
        )

        if not precio_result:
            raise ValueError("Videojuego no encontrado")

        precio = precio_result[0][0]

        # Verificar compra duplicada
        ya_comprado = self.db.consultar(
            "SELECT id_compra FROM compras WHERE id_jugador = ? AND id_juego = ?",
            (id_jugador, id_juego)
        )
        if ya_comprado:
            raise ValueError("Ya tienes este juego en tu biblioteca")

        # Verificar saldo suficiente
        if saldo < precio:
            raise ValueError(f"Saldo insuficiente. Necesitas {precio} €, tienes {saldo} €")

        # Registrar la compra
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.ejecutar(
            "INSERT INTO compras (id_jugador, id_juego, fecha) VALUES (?, ?, ?)",
            (id_jugador, id_juego, fecha)
        )

        # Actualizar el saldo del jugador
        nuevo_saldo = saldo - precio
        self.db.ejecutar(
            "UPDATE jugadores SET saldo = ? WHERE id_jugador = ?",
            (nuevo_saldo, id_jugador)
        )

        return True

    def registrar_sesion(self, id_jugador, id_juego, horas):
        """
        Registra una sesión de juego (horas jugadas)
        """
        if horas <= 0:
            raise ValueError("Las horas deben ser mayores a 0")

        # Verificar que el jugador tiene el juego
        compra = self.db.consultar(
            "SELECT id_compra FROM compras WHERE id_jugador = ? AND id_juego = ?",
            (id_jugador, id_juego)
        )

        if not compra:
            raise ValueError("No tienes este juego. Debes comprarlo primero.")

        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.ejecutar(
            "INSERT INTO sesiones (id_jugador, id_juego, horas, fecha) VALUES (?, ?, ?, ?)",
            (id_jugador, id_juego, horas, fecha)
        )

        return True

    def ranking_jugadores(self):
        """
        Ranking de jugadores por horas totales jugadas (multijugador simulado)
        """
        return self.db.consultar("""
            SELECT jugadores.nombre, COALESCE(SUM(sesiones.horas), 0) as total_horas
            FROM jugadores
            LEFT JOIN sesiones ON jugadores.id_jugador = sesiones.id_jugador
            GROUP BY jugadores.id_jugador
            ORDER BY total_horas DESC
        """)

    def ranking_videojuegos(self):
        """
        Ranking de videojuegos por horas totales jugadas
        """
        return self.db.consultar("""
            SELECT videojuegos.nombre, COALESCE(SUM(sesiones.horas), 0) as total_horas
            FROM videojuegos
            LEFT JOIN sesiones ON videojuegos.id_juego = sesiones.id_juego
            GROUP BY videojuegos.id_juego
            ORDER BY total_horas DESC
        """)

    def historial_compras(self, id_jugador):
        """
        Historial de compras de un jugador
        """
        return self.db.consultar("""
            SELECT videojuegos.nombre, compras.fecha, videojuegos.precio
            FROM compras
            JOIN videojuegos ON compras.id_juego = videojuegos.id_juego
            WHERE compras.id_jugador = ?
            ORDER BY compras.fecha DESC
        """, (id_jugador,))

    def juegos_comprados(self, id_jugador):
        """
        Lista de juegos que ha comprado un jugador
        """
        return self.db.consultar("""
            SELECT DISTINCT videojuegos.id_juego, videojuegos.nombre
            FROM compras
            JOIN videojuegos ON compras.id_juego = videojuegos.id_juego
            WHERE compras.id_jugador = ?
        """, (id_jugador,))

    def obtener_saldo(self, id_jugador):
        """
        Obtiene el saldo de un jugador
        """
        resultado = self.db.consultar(
            "SELECT saldo FROM jugadores WHERE id_jugador = ?",
            (id_jugador,)
        )
        return resultado[0][0] if resultado else 0

    def obtener_todos_los_juegos(self):
        """
        Obtiene todos los videojuegos disponibles
        """
        return self.db.consultar("SELECT * FROM videojuegos")

    def obtener_jugador(self, id_jugador):
        """
        Hidrata un objeto Jugador completo desde la base de datos.

        Carga el perfil base del jugador y lo enriquece con su biblioteca
        de juegos comprados y el historial completo de sesiones.

        Args:
            id_jugador (int): ID del jugador a recuperar.

        Returns:
            Jugador: Objeto con juegos y sesiones cargados, o None si no existe.
        """
        fila = self.db.consultar(
            "SELECT id_jugador, nombre, saldo FROM jugadores WHERE id_jugador = ?",
            (id_jugador,)
        )
        if not fila:
            return None

        jugador = Jugador(fila[0][0], fila[0][1], fila[0][2])

        juegos = self.db.consultar("""
            SELECT v.id_juego, v.nombre, v.genero, v.precio
            FROM compras c
            JOIN videojuegos v ON c.id_juego = v.id_juego
            WHERE c.id_jugador = ?
        """, (id_jugador,))
        for j in juegos:
            jugador.agregar_juego(Videojuego(j[0], j[1], j[2], j[3]))

        sesiones = self.db.consultar(
            "SELECT id_juego, horas, fecha FROM sesiones WHERE id_jugador = ?",
            (id_jugador,)
        )
        for s in sesiones:
            jugador.sesiones.append({'juego': s[0], 'horas': s[1], 'fecha': s[2]})

        return jugador

    def obtener_videojuego(self, id_juego):
        """
        Hidrata un objeto Videojuego completo desde la base de datos.

        Carga los datos base del juego y lo enriquece con las horas totales
        jugadas y el número total de ventas (compras únicas).

        Args:
            id_juego (int): ID del videojuego a recuperar.

        Returns:
            Videojuego: Objeto con estadísticas cargadas, o None si no existe.
        """
        fila = self.db.consultar(
            "SELECT id_juego, nombre, genero, precio FROM videojuegos WHERE id_juego = ?",
            (id_juego,)
        )
        if not fila:
            return None

        videojuego = Videojuego(fila[0][0], fila[0][1], fila[0][2], fila[0][3])

        horas = self.db.consultar(
            "SELECT COALESCE(SUM(horas), 0) FROM sesiones WHERE id_juego = ?",
            (id_juego,)
        )
        videojuego.total_horas_jugadas = horas[0][0]

        ventas = self.db.consultar(
            "SELECT COUNT(*) FROM compras WHERE id_juego = ?",
            (id_juego,)
        )
        videojuego.total_ventas = ventas[0][0]

        return videojuego

    def actualizar_nivel(self, id_jugador):
        """Actualiza el nivel del jugador según sus horas jugadas"""
        total_horas = self.db.consultar(
            "SELECT COALESCE(SUM(horas), 0) FROM sesiones WHERE id_jugador = ?",
            (id_jugador,)
        )[0][0]

        if total_horas >= 50:
            nivel = "expert"
        elif total_horas >= 20:
            nivel = "normal"
        else:
            nivel = "amateur"

        self.db.ejecutar(
            "UPDATE jugadores SET nivel = ? WHERE id_jugador = ?",
            (nivel, id_jugador)
        )
        return nivel