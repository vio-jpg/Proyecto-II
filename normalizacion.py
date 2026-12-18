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


def normalizar_datos(datos, barrio):
    """Convierte la respuesta de la API en un registro con el esquema común.

    Args:
        datos (dict): JSON devuelto por Open-Meteo.
        barrio (str): Nombre del barrio consultado.

    Returns:
        dict: Registro normalizado. Los datos que falten quedan en None.
    """
    # .get() no falla si falta la clave; "or {}" cubre que "current" no exista
    actual = datos.get("current") or {}

    return {
        "fecha": actual.get("time"),
        "pais": "España",
        "ciudad": "Madrid",
        "barrio": barrio,
        "latitud": _a_float(datos.get("latitude")),
        "longitud": _a_float(datos.get("longitude")),
        "temperatura": _a_float(actual.get("temperature_2m")),
        "humedad": _a_float(actual.get("relative_humidity_2m")),
        "viento": _a_float(actual.get("wind_speed_10m")),
        "lluvia": _a_float(actual.get("precipitation")),
        "fuente": "Open-Meteo",
    }
