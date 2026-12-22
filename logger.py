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


def registrar_peticion(barrio, intento, codigo, latencia, exito,
                       detalle="", reintentable=False):
    """Escribe en el log una línea estructurada por cada petición a la API.

    Formato (campos clave=valor, fáciles de buscar con grep):
        PETICION barrio="Sol" intento=1 codigo=200 latencia_ms=312 resultado=OK

    Args:
        barrio (str): Barrio consultado.
        intento (int): Número de intento (1, 2 o 3).
        codigo (int | None): Código HTTP, o None si no hubo respuesta.
        latencia (float): Segundos que tardó la petición.
        exito (bool): True si la petición funcionó.
        detalle (str): Explicación del fallo (opcional).
        reintentable (bool): True si el fallo es temporal y se va a reintentar.

    Nivel: INFO si funciona, WARNING si falla pero se reintentará y
    ERROR si falla sin remedio.
    """
    mensaje = (
        f'PETICION barrio="{barrio}" intento={intento} '
        f"codigo={codigo if codigo is not None else '-'} "
        f"latencia_ms={latencia * 1000:.0f} "
        f"resultado={'OK' if exito else 'FALLO'}"
    )

    if detalle:
        mensaje += f' detalle="{detalle}"'

    if exito:
        logger.info(mensaje)
    elif reintentable:
        logger.warning(mensaje)
    else:
        logger.error(mensaje)
