import requests
import time
from almacenamiento import guardar_datos
from config import BARRIOS_MADRID
from logger import logger

import requests
import time
from logger import logger


def obtener_clima(latitud, longitud):

    url = "https://api.open-meteo.com/v1/forecast"

    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "wind_speed_10m,"
            "precipitation"
        ),
        "timezone": "Europe/Madrid"
    }

    # Máximo de tres intentos
    for intento in range(3):

        try:
            respuesta = requests.get(
                url,
                params=parametros,
                timeout=10
            )

            codigo = respuesta.status_code

            # 200: petición correcta
            if codigo == 200:
                logger.info(
                    f"Petición correcta a Open-Meteo. HTTP {codigo}"
                )
                return respuesta.json()

            # 401: no autorizado
            elif codigo == 401:
                logger.error("HTTP 401: petición no autorizada.")
                return None

            # 403: acceso prohibido
            elif codigo == 403:
                logger.error("HTTP 403: acceso prohibido.")
                return None

            # 404: recurso no encontrado
            elif codigo == 404:
                logger.error("HTTP 404: recurso no encontrado.")
                return None

            # 429: demasiadas peticiones
            elif codigo == 429:
                logger.warning(
                    "HTTP 429: límite de peticiones alcanzado."
                )

            # 503: servicio no disponible
            elif codigo == 503:
                logger.warning(
                    "HTTP 503: servicio temporalmente no disponible."
                )

            # Otros códigos HTTP
            else:
                logger.error(
                    f"Error HTTP inesperado: {codigo}"
                )
                return None

            # Reintentos para 429 y 503
            if intento < 2:
                espera = 2 ** intento
                logger.info(
                    f"Nuevo intento en {espera} segundos."
                )
                time.sleep(espera)

        except requests.exceptions.Timeout:
            logger.error("Tiempo de espera agotado al conectar con Open-Meteo.")

        except requests.exceptions.ConnectionError:
            logger.error("No se pudo establecer conexión con Open-Meteo.")

        except requests.exceptions.RequestException as error:
            logger.error(f"Error de petición: {error}")
            return None

        # Reintentos para errores de red y timeout
        if intento < 2:
            espera = 2 ** intento
            time.sleep(espera)

    logger.error(
        "Se agotaron los tres intentos de conexión con Open-Meteo."
    )
    return None



from normalizacion import normalizar_datos


if __name__ == "__main__":

    for barrio, coordenadas in BARRIOS_MADRID.items():

        latitud, longitud = coordenadas

        try:
            datos = obtener_clima(latitud, longitud)

            registro = normalizar_datos(datos, barrio)

            guardar_datos(registro)

            print(f"{barrio}: {registro['temperatura']} °C")

        except requests.exceptions.RequestException as error:
            print(f"Error en {barrio}: {error}")

        except ValueError as error:
            print(f"❌ No se guarda nada: {error}")
            break

        finally:
            time.sleep(1)
