import requests
import time
from almacenamiento import guardar_datos
from config import BARRIOS_MADRID


def obtener_clima(latitud, longitud):

    url = "https://api.open-meteo.com/v1/forecast"

    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
        "timezone": "Europe/Madrid"
    }

    for intento in range(3):

        try:
            respuesta = requests.get(
                url,
                params=parametros,
                timeout=10
            )

            respuesta.raise_for_status()

            return respuesta.json()

        except requests.exceptions.RequestException as error:

            print(f"Intento {intento + 1}/3 fallido: {error}")

            if intento == 2:
                raise

            time.sleep(2 ** intento)

"""Normalización: convierte la respuesta de Open-Meteo al formato interno."""


def _a_float(valor):
    """Convierte un valor a float.

    Args:
        valor: Dato recibido de la API (número, texto o None).

    Returns:
        float | None: El número, o None si falta o no es válido.
    """
    try:
        return None if valor is None else float(valor)
    except (TypeError, ValueError):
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

        finally:
            time.sleep(1)
        except requests.exceptions.RequestException as error:
            print(f"Error en {barrio}: {error}")

        except ValueError as error:
            print(f"❌ No se guarda nada: {error}")
            break
