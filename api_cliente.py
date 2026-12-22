import time

import requests

from logger import logger, registrar_peticion


def obtener_clima(latitud, longitud, barrio="desconocido"):
    """Pide el clima actual a Open-Meteo y deja una línea de log por petición.

    Reintenta hasta 3 veces ante timeout, fallo de red, 429 o 503.

    Args:
        latitud (float): Latitud del barrio.
        longitud (float): Longitud del barrio.
        barrio (str): Nombre del barrio, solo para el log.

    Returns:
        dict | None: JSON de la API, o None si no se pudo obtener.
    """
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

        numero = intento + 1                  # 1, 2, 3 para mostrarlo en el log
        inicio = time.perf_counter()          # empieza a contar la latencia

        try:
            respuesta = requests.get(
                url,
                params=parametros,
                timeout=10
            )

            latencia = time.perf_counter() - inicio
            codigo = respuesta.status_code

            # 200: petición correcta
            if codigo == 200:
                registrar_peticion(barrio, numero, codigo, latencia, exito=True)
                return respuesta.json()

            # 401: no autorizado
            elif codigo == 401:
                registrar_peticion(barrio, numero, codigo, latencia,
                                   exito=False, detalle="no autorizado")
                return None

            # 403: acceso prohibido
            elif codigo == 403:
                registrar_peticion(barrio, numero, codigo, latencia,
                                   exito=False, detalle="acceso prohibido")
                return None

            # 404: recurso no encontrado
            elif codigo == 404:
                registrar_peticion(barrio, numero, codigo, latencia,
                                   exito=False, detalle="recurso no encontrado")
                return None

            # 429: demasiadas peticiones (se reintenta)
            elif codigo == 429:
                registrar_peticion(barrio, numero, codigo, latencia,
                                   exito=False, reintentable=True,
                                   detalle="límite de peticiones alcanzado")

            # 503: servicio no disponible (se reintenta)
            elif codigo == 503:
                registrar_peticion(barrio, numero, codigo, latencia,
                                   exito=False, reintentable=True,
                                   detalle="servicio no disponible")

            # Otros códigos HTTP
            else:
                registrar_peticion(barrio, numero, codigo, latencia,
                                   exito=False, detalle="error HTTP inesperado")
                return None

        except requests.exceptions.Timeout:
            registrar_peticion(barrio, numero, None, time.perf_counter() - inicio,
                               exito=False, reintentable=True,
                               detalle="tiempo de espera agotado")

        except requests.exceptions.ConnectionError:
            registrar_peticion(barrio, numero, None, time.perf_counter() - inicio,
                               exito=False, reintentable=True,
                               detalle="sin conexión")

        except requests.exceptions.RequestException as error:
            registrar_peticion(barrio, numero, None, time.perf_counter() - inicio,
                               exito=False, detalle=f"error de petición: {error}")
            return None

        # Espera antes del siguiente intento (1 s, 2 s)
        if intento < 2:
            espera = 2 ** intento
            logger.info(f'Nuevo intento de "{barrio}" en {espera} segundos.')
            time.sleep(espera)

    logger.error(
        f'Se agotaron los tres intentos de conexión con Open-Meteo para "{barrio}".'
    )
    return None
