import requests
import time

from almacenamiento import guardar_datos, obtener_ultimo_registro
from config import BARRIOS_MADRID
from logger import logger
from normalizacion import normalizar_datos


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




if __name__ == "__main__":

    for barrio, coordenadas in BARRIOS_MADRID.items():

        latitud, longitud = coordenadas

        try:
            datos = obtener_clima(latitud, longitud)

            # Si falla la conexión, utilizamos la caché
            if datos is None:

                logger.warning(
                    f"Sin conexión con Open-Meteo para {barrio}. "
                    "Consultando caché local."
                )

                registro = obtener_ultimo_registro(barrio)

                if registro is None:
                    print(
                        f"❌ {barrio}: sin conexión y sin datos guardados."
                    )
                    continue

                print(
                    f"⚠️ {barrio}: usando datos guardados "
                    f"(caché): {registro['temperatura']} °C"
                )

                continue

            # Si la conexión funciona, normalizamos y guardamos
            registro = normalizar_datos(datos, barrio)

            guardado = guardar_datos(registro)
            if guardado:
                 print(
                      f"✅ {barrio}: {registro['temperatura']} °C "
                      "(registro guardado)"
                      )
            else:
                print(
                    f"ℹ️ {barrio}: el registro ya existía en el histórico."
                    )
        except requests.exceptions.RequestException as error:
            logger.error(f"Error de red en {barrio}: {error}")
            print(f"❌ Error de conexión en {barrio}.")

        except (ValueError, KeyError, TypeError) as error:
            logger.error(f"Error procesando datos de {barrio}: {error}")
            print(f"❌ No se pudieron procesar los datos de {barrio}.")

        finally:
            time.sleep(1)
