"""Valida las funciones de entrada existentes en main (sin teclado real)."""
from datetime import date
import logging
import pytest
import validaciones as v


def entradas(monkeypatch, *valores):
    respuestas = iter(valores)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(respuestas))


@pytest.mark.parametrize("funcion,minimo,maximo", [
    (v.get_valid_temperature, -20, 50),
    (v.get_valid_humidity, 0, 100),
    (v.get_valid_wind, 0, 150),
    (v.get_valid_rain, 0, 500),
])
@pytest.mark.parametrize("extremo", ["min", "max"])
def test_limites_inclusivos(monkeypatch, funcion, minimo, maximo, extremo):
    valor = minimo if extremo == "min" else maximo
    entradas(monkeypatch, str(valor))
    assert funcion() == valor


@pytest.mark.parametrize("funcion,minimo,maximo", [
    (v.get_valid_temperature, -20, 50),
    (v.get_valid_humidity, 0, 100),
    (v.get_valid_wind, 0, 150),
    (v.get_valid_rain, 0, 500),
])
def test_rechaza_y_repite(monkeypatch, caplog, capsys, funcion, minimo, maximo):
    entradas(monkeypatch, "texto", "", "nan", "inf", "-inf",
             str(minimo-1), str(maximo+1), " 12,5 ")
    with caplog.at_level(logging.WARNING, logger="clim_app"):
        assert funcion() == 12.5
    assert len([r for r in caplog.records if r.name == "clim_app"]) == 7
    assert capsys.readouterr().out.count("Error:") == 7


@pytest.mark.parametrize("fecha", ["2026-12-22", "2024-02-29", "2000-01-01"])
def test_fechas_validas(fecha):
    assert v.is_valid_date(fecha)


@pytest.mark.parametrize("fecha", ["", "2026-02-29", "2026-02-30", "2026-13-01",
                                     "2026-00-01", "22/12/2026", "2026-1-01",
                                     "abcd-ef-gh", "2026-12-22T10:30"])
def test_fechas_invalidas(fecha):
    assert not v.is_valid_date(fecha)


def test_fecha_por_defecto(monkeypatch):
    entradas(monkeypatch, " ")
    assert v.get_valid_date() == date.today().strftime("%Y-%m-%d")


def test_fecha_repite(monkeypatch, capsys):
    entradas(monkeypatch, "2026-02-30", " 2024-02-29 ")
    assert v.get_valid_date() == "2024-02-29"
    assert "Invalid date" in capsys.readouterr().out


def test_zona_repite_hasta_opcion_valida(monkeypatch, caplog, capsys):
    entradas(monkeypatch, "abc", "0", str(len(v.MADRID_STATIONS)+1),
             str(len(v.MADRID_STATIONS)))
    with caplog.at_level(logging.WARNING, logger="clim_app"):
        assert v.get_valid_zone() == list(v.MADRID_STATIONS)[-1]
    assert "3195" in capsys.readouterr().out
    assert len([r for r in caplog.records if r.name == "clim_app"]) == 3


def test_duplicado_fecha_y_zona():
    datos = [{"fecha": "2026-12-22", "zona": "Madrid Centro"}]
    assert v.is_duplicate(datos, "2026-12-22", "MADRID CENTRO")
    assert not v.is_duplicate(datos, "2026-12-23", "Madrid Centro")
    assert not v.is_duplicate(datos, "2026-12-22", "Getafe")
    assert not v.is_duplicate([], "2026-12-22", "Getafe")
