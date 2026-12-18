
# Importamos el logger centralizado
from logger import logger


def evaluate_alerts(record: dict) -> list[str]:
    """
    Evalúa un registro climático y devuelve una lista
    con las alertas activadas.

    Claves esperadas:
    temperatura, viento, lluvia y humedad.
    """

    alerts = []

    temp = record.get("temperatura")
    wind = record.get("viento")
    rain = record.get("lluvia")
    humidity = record.get("humedad")

    # 1. Alertas de temperatura
    if temp is not None:
        if temp >= 40.0:
            alerts.append(
                "🔴 ALERTA ROJA POR CALOR EXTREMO (>= 40°C)"
            )
        elif temp >= 35.0:
            alerts.append(
                "🟠 ALERTA NARANJA POR CALOR (>= 35°C)"
            )
        elif temp <= 0.0:
            alerts.append(
                "🔵 ALERTA AZUL POR FRÍO EXTREMO (<= 0°C)"
            )

    # 2. Alerta por viento fuerte
    if wind is not None and wind >= 70.0:
        alerts.append(
            "💨 ALERTA POR VIENTO FUERTE (>= 70 km/h)"
        )

    # 3. Alerta por lluvia intensa
    if rain is not None and rain >= 30.0:
        alerts.append(
            "🌧️ ALERTA POR LLUVIA INTENSA (>= 30 mm)"
        )

    # 4. Alertas por humedad
    if humidity is not None:
        if humidity >= 90.0:
            alerts.append(
                "💧 ALERTA POR HUMEDAD EXTREMA (>= 90%)"
            )
        elif humidity <= 20.0:
            alerts.append(
                "💧 ALERTA POR HUMEDAD BAJA (<= 20%)"
            )

    # 5. Registrar las alertas en el log
    if alerts:
        zone = record.get("zona", "Desconocida")
        date_str = record.get("fecha", "Sin fecha")

        for alert in alerts:
            logger.warning(
                f"Alerta activada en {zone} ({date_str}): {alert}"
            )

    return alerts
