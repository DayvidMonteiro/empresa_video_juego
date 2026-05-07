# Configuración centralizada del proyecto

import os

# Clave secreta para sesiones (cámbiala en producción)
SECRET_KEY = "clave_segura_para_el_curso_gamesdvd"

# Nombre de la base de datos
DATABASE_NAME = "gamesdvd.db"

# Archivo de logs
LOG_FILE = "logs/app.log"

# Asegurar que la carpeta logs existe
os.makedirs("logs", exist_ok=True)