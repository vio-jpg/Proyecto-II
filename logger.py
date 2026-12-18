import logging
import os

# 1. Creamos la carpeta 'logs' automáticamente si no existe (no da error si ya existe)
os.makedirs("logs", exist_ok=True)

# 2. Creamos un registrador (logger) propio para nuestra aplicación
logger = logging.getLogger("clim_app")
# Establecemos que registre desde el nivel INFO hacia arriba (INFO, WARNING, ERROR)
logger.setLevel(logging.INFO)

# 3. Evitamos duplicar manejadores si el módulo se importa varias veces
if not logger.handlers:
    # Definimos el archivo donde se guardarán los logs (en UTF-8 para tildes y emojis)
    file_handler = logging.FileHandler("logs/clim_app.log", encoding="utf-8")
    
    # Definimos el formato exacto que pide la tarjeta: fecha | nivel | mensaje
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Conectamos el formato al archivo y el archivo al logger
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
