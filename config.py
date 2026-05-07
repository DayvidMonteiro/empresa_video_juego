# Configuración centralizada del proyecto

import os

# Clave secreta para sesiones (cámbiala en producción)
SECRET_KEY = os.environ.get("SECRET_KEY", "clave_segura_para_el_curso_gamesdvd")

# Nombre de la base de datos
DATABASE_NAME = os.environ.get("DATABASE_NAME", "gamesdvd.db")

# Archivo de logs
LOG_FILE = os.environ.get("LOG_FILE", "app.log")

# Asegurar que la carpeta logs existe solo si no apunta a un fichero raíz
_log_dir = os.path.dirname(LOG_FILE)
if _log_dir:
    os.makedirs(_log_dir, exist_ok=True)