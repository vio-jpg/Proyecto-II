"""Normalización: campos, tipos, nulos y contenido no mutado."""
from copy import deepcopy
import pytest
from normalizacion import normalizar_datos


def test_esquema_completo_y_conversion():
    original = {"latitude": "40.4", "longitude": "-3.7", "current": {
        "time": "2026-12-22T10:30", "temperature_2m": "8.5",
        "relative_humidity_2m": 60, "wind_speed_10m": "0", "precipitation": 0}}
    copia = deepcopy(original)
    assert normalizar_datos(original, "Malasaña") == {
        "fecha": "2026-12-22T10:30", "pais": "España", "ciudad": "Madrid",
        "barrio": "Malasaña", "latitud": 40.4, "longitud": -3.7,
        "temperatura": 8.5, "humedad": 60.0, "viento": 0.0, "lluvia": 0.0,
        "fuente": "Open-Meteo"}
    assert original == copia


@pytest.mark.parametrize("valor", [None, "texto", [], {}, ""])
def test_conversion_imposible_devuelve_none(valor):
    r = normalizar_datos({"current": {"temperature_2m": valor}}, "Sol")
    assert r["temperatura"] is None


@pytest.mark.parametrize("current", [None, {}, []])
def test_current_vacio(current):
    r = normalizar_datos({"current": current}, "Sol")
    assert r["fecha"] is None and r["temperatura"] is None
