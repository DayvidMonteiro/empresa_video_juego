# Clase para manejar la base de datos SQLite

import sqlite3
import os


class Database:
    def __init__(self, db_name):
        """Inicializa la conexión con la base de datos"""
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self._connect()

    def _connect(self):
        """Establece la conexión con la base de datos"""
        self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()

    def ejecutar(self, query, params=()):
        """Ejecuta una consulta que no devuelve resultados (INSERT, UPDATE, DELETE)"""
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return self.cursor.lastrowid
        except Exception as e:
            print(f"Error en ejecutar: {e}")
            self.conn.rollback()
            raise e

    def consultar(self, query, params=()):
        """Ejecuta una consulta que devuelve resultados (SELECT)"""
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error en consultar: {e}")
            return []

    def cerrar(self):
        """Cierra la conexión con la base de datos"""
        if self.conn:
            self.conn.close()

    def crear_tablas(self):
        """Crea las tablas necesarias si no existen"""
        queries = [
            # Tabla de usuarios (para login)
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                rol TEXT NOT NULL
            )
            """,
            # Tabla de jugadores (perfil de juego)
            """
            CREATE TABLE IF NOT EXISTS jugadores (
                id_jugador INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                saldo REAL DEFAULT 0,
                nivel TEXT DEFAULT 'normal',
                email TEXT
            )
            """,
            # Tabla de videojuegos
            """
            CREATE TABLE IF NOT EXISTS videojuegos (
                id_juego INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                genero TEXT,
                precio REAL DEFAULT 0
            )
            """,
            # Tabla de compras
            """
            CREATE TABLE IF NOT EXISTS compras (
                id_compra INTEGER PRIMARY KEY AUTOINCREMENT,
                id_jugador INTEGER,
                id_juego INTEGER,
                fecha TEXT,
                FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador),
                FOREIGN KEY (id_juego) REFERENCES videojuegos(id_juego)
            )
            """,
            # Tabla de sesiones de juego
            """
            CREATE TABLE IF NOT EXISTS sesiones (
                id_sesion INTEGER PRIMARY KEY AUTOINCREMENT,
                id_jugador INTEGER,
                id_juego INTEGER,
                horas REAL,
                fecha TEXT,
                FOREIGN KEY (id_jugador) REFERENCES jugadores(id_jugador),
                FOREIGN KEY (id_juego) REFERENCES videojuegos(id_juego)
            )
            """
        ]

        for query in queries:
            self.ejecutar(query)

        self._migrar_columnas()

    def _migrar_columnas(self):
        """Agrega columnas nuevas a tablas existentes si aún no están presentes."""
        columnas_existentes = {
            row[1] for row in self.consultar("PRAGMA table_info(jugadores)")
        }
        if "nivel" not in columnas_existentes:
            self.ejecutar("ALTER TABLE jugadores ADD COLUMN nivel TEXT DEFAULT 'normal'")
        if "email" not in columnas_existentes:
            self.ejecutar("ALTER TABLE jugadores ADD COLUMN email TEXT")