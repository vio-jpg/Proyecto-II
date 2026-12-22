"""Ingesta automática: pide, normaliza y guarda los datos de todos los barrios."""

import time

from almacenamiento import guardar_datos, obtener_ultimo_registro
from api_cliente import obtener_clima
from config import BARRIOS_MADRID
from logger import logger
from normalizacion import normalizar_datos

# Pausa entre peticiones, para no saturar el servidor de Open-Meteo
PAUSA_SEGUNDOS = 1


def _usar_cache(barrio, resumen):
    """Muestra el último dato guardado de un barrio cuando la API no responde.

    Args:
        barrio (str): Nombre del barrio.
        resumen (dict): Contadores de la ingesta, que se actualizan aquí.
    """
    logger.warning(f"Sin conexión con Open-Meteo para {barrio}. Consultando caché local.")
    registro = obtener_ultimo_registro(barrio)

    if registro is None:
        resumen["sin_datos"] += 1
        print(f"❌ {barrio}: sin conexión y sin datos guardados.")
        return

    resumen["cache"] += 1
    print(
        f"⚠️ {barrio}: usando datos guardados ({registro['fecha']}): "
        f"{registro['temperatura']} °C"
    )


def ejecutar_ingesta():
    """Recorre todos los barrios: pide el clima, lo normaliza y lo guarda.

    Si la API no responde usa el último dato guardado. Si el histórico JSON
    está corrupto, se detiene sin guardar nada más.

    Returns:
        dict: Resumen con los contadores guardados, duplicados, cache,
        sin_datos y errores.
    """
    resumen = {"guardados": 0, "duplicados": 0, "cache": 0, "sin_datos": 0, "errores": 0}
    logger.info("Ingesta automática iniciada.")

    for barrio, (latitud, longitud) in BARRIOS_MADRID.items():
        try:
            datos = obtener_clima(latitud, longitud)

            if datos is None:
                _usar_cache(barrio, resumen)
                continue

            registro = normalizar_datos(datos, barrio)

            # Sin fecha no se puede identificar ni evitar duplicados: no se guarda
            if registro["fecha"] is None:
                logger.error(f"Respuesta sin datos para {barrio}: {datos}")
                print(f"❌ {barrio}: la API respondió sin datos.")
                resumen["errores"] += 1
                continue

            if guardar_datos(registro):
                resumen["guardados"] += 1
                print(f"✅ {barrio}: {registro['temperatura']} °C (registro guardado)")
            else:
                resumen["duplicados"] += 1
                print(f"ℹ️ {barrio}: el registro ya existía en el histórico.")

        except ValueError as error:
            # El único ValueError posible aquí es el de un JSON corrupto
            logger.error(f"Histórico corrupto, se detiene la ingesta: {error}")
            print(f"❌ No se guarda nada más: {error}")
            resumen["errores"] += 1
            break

        except (KeyError, TypeError) as error:
            logger.error(f"Error procesando datos de {barrio}: {error}")
            print(f"❌ No se pudieron procesar los datos de {barrio}.")
            resumen["errores"] += 1

        finally:
            time.sleep(PAUSA_SEGUNDOS)

    logger.info(f"Ingesta automática terminada: {resumen}")
    return resumen
