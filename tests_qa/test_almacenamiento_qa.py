"""Lectura del histórico y caché sin usar el JSON de producción."""
import json
from unittest.mock import Mock
import pytest
import almacenamiento as a


def test_historico_inexistente(tmp_path):
    ruta = tmp_path / "ausente.json"
    assert a.cargar_datos(ruta) == []
    assert not ruta.exists()


def test_historico_solo_espacios(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text(" \n\t ", encoding="utf-8")
    assert a.cargar_datos(ruta) == []


def test_ultimo_registro_del_barrio(monkeypatch):
    datos = [
        {"barrio": "Sol", "fecha": "2026-12-21"},
        {"barrio": "Sol", "fecha": "2026-12-22"},
        {"barrio": "Retiro", "fecha": "2026-12-23"},
    ]
    monkeypatch.setattr(a, "cargar_datos", lambda: datos)
    assert a.obtener_ultimo_registro("Sol") == datos[1]
    assert a.obtener_ultimo_registro("Retiro") == datos[2]
    assert a.obtener_ultimo_registro("Chueca") is None


def test_fallo_de_reemplazo_conserva_historico(tmp_path, monkeypatch):
    ruta = tmp_path / "datos.json"
    primero = {"fecha": "2026-12-22", "barrio": "Sol", "fuente": "manual"}
    segundo = {**primero, "barrio": "Retiro"}
    a.guardar_datos(primero, ruta)
    original = ruta.read_bytes()
    monkeypatch.setattr(a.os, "replace", Mock(side_effect=OSError("disco no disponible")))
    with pytest.raises(OSError):
        a.guardar_datos(segundo, ruta)
    assert ruta.read_bytes() == original
    assert json.loads(original) == [primero]
