"""Umbrales exactos, simultaneidad y registro de alertas."""
import logging
import pytest
from alertas import evaluate_alerts


@pytest.mark.parametrize("campo,valor,texto", [
    ("temperatura", 0, "FRÍO EXTREMO"),
    ("temperatura", -20, "FRÍO EXTREMO"),
    ("temperatura", 35, "NARANJA"),
    ("temperatura", 39.9, "NARANJA"),
    ("temperatura", 40, "ROJA"),
    ("temperatura", 50, "ROJA"),
    ("viento", 70, "VIENTO FUERTE"),
    ("lluvia", 30, "LLUVIA INTENSA"),
    ("humedad", 90, "HUMEDAD EXTREMA"),
    ("humedad", 20, "HUMEDAD BAJA"),
])
def test_umbral_alerta(campo, valor, texto):
    alertas = evaluate_alerts({campo: valor})
    assert len(alertas) == 1
    assert texto in alertas[0]


@pytest.mark.parametrize("registro", [
    {},
    {"temperatura": None, "humedad": None, "viento": None, "lluvia": None},
    {"temperatura": 0.1, "humedad": 20.1, "viento": 69.9, "lluvia": 29.9},
    {"temperatura": 34.9, "humedad": 89.9, "viento": 0, "lluvia": 0},
])
def test_no_hay_alerta(registro):
    assert evaluate_alerts(registro) == []


def test_alertas_simultaneas_y_log(caplog):
    registro = {"temperatura": 40, "viento": 70, "lluvia": 30, "humedad": 90,
                "zona": "Sol", "fecha": "2026-12-22T10:30"}
    with caplog.at_level(logging.WARNING, logger="clim_app"):
        alertas = evaluate_alerts(registro)
    assert len(alertas) == 4
    avisos = [r for r in caplog.records if r.name == "clim_app"]
    assert len(avisos) == 4
    assert all("Sol (2026-12-22T10:30)" in r.getMessage() for r in avisos)
    assert all(r.levelno == logging.WARNING for r in avisos)
