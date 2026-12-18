# Importamos el logger centralizado para registrar cada alerta meteorológica activada
from logger import logger
def evaluate_alerts(record: dict) -> list[str]:
    """
    Evalúa un registro climático y devuelve una lista con las alertas activadas.
    Claves esperadas en 'record': 'temperatura', 'viento', 'lluvia'.
    """
    alerts = []

    temp = record.get("temperatura", 0.0)
    wind = record.get("viento", 0.0)
    rain = record.get("lluvia", 0.0)
    humidity = record.get("humedad", 0.0)

    # 1. Alerta por calor extremo
    if temp >= 40.0:
        alerts.append("🔴 ALERTA ROJA POR CALOR EXTREMO (>= 40°C)")
    elif temp >= 35.0:
        alerts.append("🟠 ALERTA NARANJA POR CALOR (>= 35°C)")    
    elif temp <= 0.0:
        alerts.append("🔵 ALERTA AZUL POR FRÍO EXTREMO (<= 0°C)")   

    # 2. Alerta por viento fuerte
    if wind >= 70.0:
        alerts.append("💨 ALERTA POR VIENTO FUERTE (>= 70 km/h)")

    # 3. Alerta por lluvia intensa
    if rain >= 30.0:
        alerts.append("🌧️ ALERTA POR LLUVIA INTENSA (>= 30 mm)")

    # Alerta por humedad extrema
    if humidity >= 90.0:
        alerts.append("💧 ALERTA POR HUMEDAD EXTREMA (>= 90%)")
    elif humidity <= 20.0:
        alerts.append("💧 ALERTA POR HUMEDAD BAJA (<= 20%)")

    # Si se activó al menos una alerta, registramos cada una en el log con nivel WARNING
    if alerts:
      zone = record.get("zona", "Desconocida")
      date_str = record.get("fecha", "Sin fecha")
      for alert in alerts:
        logger.warning(f"Alerta activada en {zone} ({date_str}): {alert}")

    return alerts
