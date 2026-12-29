"""Integración API simulada + normalización real + histórico JSON temporal."""
from unittest.mock import Mock
import pytest
import requests
import api_cliente
import almacenamiento as a
import ingesta


def tiempo():
    return {"latitude": 40.4, "longitude": -3.7, "current": {
        "time": "2026-12-22T10:30", "temperature_2m": 9.5,
        "relative_humidity_2m": 70, "wind_speed_10m": 11.0, "precipitation": 0.0}}


def respuesta(datos):
    r = Mock(status_code=200)
    r.json.return_value = datos
    return r


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    ruta = tmp_path / "historico.json"
    zonas = {"Sol": (40.4, -3.7), "Retiro": (40.41, -3.68)}
    # La ruta es un argumento por defecto capturado al definir cargar_datos
    # y guardar_datos: no basta con cambiar a.RUTA.
    cargar_real = a.cargar_datos
    guardar_real = a.guardar_datos
    monkeypatch.setattr(a, "cargar_datos", lambda ruta=ruta: cargar_real(ruta))
    monkeypatch.setattr(ingesta, "guardar_datos", lambda r: guardar_real(r, ruta))
    monkeypatch.setattr(ingesta, "BARRIOS_MADRID", zonas)
    get = Mock()
    monkeypatch.setattr(api_cliente.requests, "get", get)
    monkeypatch.setattr(ingesta.time, "sleep", lambda _: None)
    return ruta, get


def test_ingesta_completa_y_repetida(entorno):
    ruta, get = entorno
    get.return_value = respuesta(tiempo())
    assert ingesta.ejecutar_ingesta() == {
        "guardados": 2, "duplicados": 0, "cache": 0, "sin_datos": 0, "errores": 0}
    datos = a.cargar_datos(ruta)
    assert [r["barrio"] for r in datos] == ["Sol", "Retiro"]
    assert all(r["temperatura"] == 9.5 and r["fuente"] == "Open-Meteo" for r in datos)
    original = ruta.read_bytes()
    assert ingesta.ejecutar_ingesta()["duplicados"] == 2
    assert ruta.read_bytes() == original
    assert get.call_count == 4


def test_ingesta_sin_red_recupera_historico(entorno):
    ruta, get = entorno
    get.return_value = respuesta(tiempo())
    ingesta.ejecutar_ingesta()
    original = ruta.read_bytes()
    get.side_effect = requests.exceptions.ConnectionError("sin conexión")
    resumen = ingesta.ejecutar_ingesta()
    assert resumen == {"guardados": 0, "duplicados": 0, "cache": 2,
                       "sin_datos": 0, "errores": 0}
    assert ruta.read_bytes() == original


def test_ingesta_historico_corrupto_no_sobrescribe(entorno):
    ruta, get = entorno
    ruta.write_text("{", encoding="utf-8")
    get.return_value = respuesta(tiempo())
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["errores"] == 1
    assert resumen["guardados"] == 0
    assert get.call_count == 1
    assert ruta.read_text(encoding="utf-8") == "{"


def test_ingesta_error_de_tipo_continua(entorno):
    ruta, get = entorno
    get.return_value = respuesta(tiempo())
    original = ingesta.normalizar_datos
    def normalizar(datos, barrio):
        if barrio == "Sol":
            raise TypeError("dato no compatible")
        return original(datos, barrio)
    # Error controlado de transformación, seguido de una zona válida.
    from unittest.mock import patch
    with patch.object(ingesta, "normalizar_datos", side_effect=normalizar):
        resumen = ingesta.ejecutar_ingesta()
    assert resumen["errores"] == resumen["guardados"] == 1
    assert [r["barrio"] for r in a.cargar_datos(ruta)] == ["Retiro"]
