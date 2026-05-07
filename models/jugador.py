# Modelo de Jugador

class Jugador:
    def __init__(self, id_jugador, nombre, saldo=0):
        self.id_jugador = id_jugador
        self.nombre = nombre
        self.saldo = saldo
        self.juegos_comprados = []
        self.sesiones = []

    def puede_comprar(self, precio):
        """Verifica si el jugador tiene saldo suficiente"""
        return self.saldo >= precio

    def descontar_saldo(self, precio):
        """Descuenta el saldo del jugador"""
        if self.puede_comprar(precio):
            self.saldo -= precio
            return True
        return False

    def agregar_juego(self, juego):
        """Agrega un juego a la lista de juegos comprados"""
        self.juegos_comprados.append(juego)

    def registrar_sesion(self, juego, horas):
        """Registra una sesión de juego"""
        self.sesiones.append({
            'juego': juego,
            'horas': horas,
            'fecha': None  # Se asignará en la base de datos
        })

    def total_horas(self):
        """Calcula el total de horas jugadas"""
        return sum(s['horas'] for s in self.sesiones)

    def __str__(self):
        return f"Jugador: {self.nombre} (Saldo: {self.saldo}€)"