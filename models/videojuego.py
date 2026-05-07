# Modelo de Videojuego

class Videojuego:
    def __init__(self, id_juego, nombre, genero, precio):
        self.id_juego = id_juego
        self.nombre = nombre
        self.genero = genero
        self.precio = precio
        self.total_horas_jugadas = 0
        self.total_ventas = 0

    def incrementar_ventas(self):
        """Incrementa el contador de ventas"""
        self.total_ventas += 1

    def agregar_horas(self, horas):
        """Agrega horas jugadas al total"""
        self.total_horas_jugadas += horas

    def __str__(self):
        return f"{self.nombre} - {self.genero} - {self.precio}€"