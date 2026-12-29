"""Estadísticas comprobadas contra resultados conocidos."""
import pytest
from estadistica import (
    INDICATORS, calculate_indicator_metrics, calculate_full_summary,
    display_console_summary,
)


@pytest.fixture
def registros():
    return [
        {"temperatura": -2, "humedad": 40, "viento": 0, "lluvia": 0},
        {"temperatura": 10, "humedad": 80, "viento": 10, "lluvia": 3},
        {"temperatura": 15, "humedad": 90, "viento": 20, "lluvia": 7},
    ]


@pytest.mark.parametrize("indicador,esperado", [
    ("temperatura", {"min": -2, "max": 15, "avg": 7.67, "total_records": 3}),
    ("humedad", {"min": 40, "max": 90, "avg": 70.0, "total_records": 3}),
    ("viento", {"min": 0, "max": 20, "avg": 10.0, "total_records": 3}),
    ("lluvia", {"min": 0, "max": 7, "avg": 3.33, "total_records": 3}),
])
def test_metricas(registros, indicador, esperado):
    assert calculate_indicator_metrics(registros, indicador) == esperado


def test_un_solo_registro():
    assert calculate_indicator_metrics([{"temperatura": "4.5"}], "temperatura") == {
        "min": 4.5, "max": 4.5, "avg": 4.5, "total_records": 1}


def test_sin_registros():
    assert calculate_indicator_metrics([], "temperatura") is None
    assert calculate_full_summary([]) == {}


def test_resumen_completo_no_modifica_datos(registros):
    copia = [dict(r) for r in registros]
    resumen = calculate_full_summary(registros)
    assert set(resumen) == set(INDICATORS)
    assert all(v["total_records"] == 3 for v in resumen.values())
    assert registros == copia


def test_resumen_consola(registros, capsys):
    display_console_summary("Madrid", calculate_full_summary(registros))
    salida = capsys.readouterr().out
    for texto in ("MADRID", "3 records", "Temperature", "Humidity", "Wind", "Rain",
                  "7.67 °C", "70.0 %", "10.0 km/h", "3.33 mm"):
        assert texto in salida


def test_resumen_consola_sin_registros(capsys):
    display_console_summary("Madrid", {})
    assert "Not enough data" in capsys.readouterr().out
