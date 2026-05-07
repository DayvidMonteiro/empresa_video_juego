# Utilidades de autenticación (hash de contraseñas)

import hashlib


def hash_password(password):
    """
    Genera un hash SHA-256 de la contraseña.
    Esto es más seguro que almacenar contraseñas en texto plano.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verificar_password(password, hash_password_almacenado):
    """
    Verifica si una contraseña coincide con su hash.
    """
    return hash_password(password) == hash_password_almacenado