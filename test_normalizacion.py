from normalizacion import normalizar_datos

RESPUESTA = {
    "latitude": 40.417583,
    "longitude": -3.739399,
    "current": {
        "time": "2026-12-18T12:30",
        "temperature_2m": 8.8,
        "relative_humidity_2m": 88,
        "wind_speed_10m": 12.7,
        "precipitation": 0.0,
    },
}


def test_respuesta_completa():
    registro = normalizar_datos(RESPUESTA, "Sol")
    assert registro["barrio"] == "Sol"
    assert registro["temperatura"] == 8.8
    assert registro["humedad"] == 88.0
    assert registro["fuente"] == "Open-Meteo"


def test_campo_nulo():
    respuesta = {"current": {"time": "2026-12-18T12:30", "temperature_2m": None}}
    registro = normalizar_datos(respuesta, "Sol")
    assert registro["temperatura"] is None
    assert registro["viento"] is None


def test_respuesta_vacia():
    registro = normalizar_datos({}, "Sol")
    assert registro["fecha"] is None
    assert registro["barrio"] == "Sol"
