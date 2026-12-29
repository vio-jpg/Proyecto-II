"""Ramas HTTP y política de reintentos, sin tráfico de red."""
from unittest.mock import Mock, call
import logging
import pytest
import requests
import api_cliente


def respuesta(codigo, datos=None):
    r = Mock(status_code=codigo)
    r.json.return_value = {"current": {}} if datos is None else datos
    return r


@pytest.fixture
def red(monkeypatch):
    get = Mock()
    sleep = Mock()
    monkeypatch.setattr(api_cliente.requests, "get", get)
    monkeypatch.setattr(api_cliente.time, "sleep", sleep)
    return get, sleep


def test_parametros_peticion(red):
    get, sleep = red
    datos = {"current": {"temperature_2m": 10}}
    get.return_value = respuesta(200, datos)
    assert api_cliente.obtener_clima(40.4168, -3.7038, "Sol") == datos
    get.assert_called_once_with(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": 40.4168, "longitude": -3.7038,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
                "timezone": "Europe/Madrid"}, timeout=10)
    sleep.assert_not_called()


@pytest.mark.parametrize("codigo", [401, 403, 404, 400, 500])
def test_error_http_definitivo(red, codigo):
    get, sleep = red
    r = respuesta(codigo)
    get.return_value = r
    assert api_cliente.obtener_clima(40.4, -3.7, "Sol") is None
    assert get.call_count == 1
    r.json.assert_not_called()
    sleep.assert_not_called()


@pytest.mark.parametrize("codigo", [429, 503])
def test_reintentos_agotados(red, codigo):
    get, sleep = red
    get.return_value = respuesta(codigo)
    assert api_cliente.obtener_clima(40.4, -3.7, "Sol") is None
    assert get.call_count == 3
    assert sleep.call_args_list == [call(1), call(2)]


@pytest.mark.parametrize("error", [requests.exceptions.Timeout, requests.exceptions.ConnectionError])
def test_recuperacion_red(red, error):
    get, sleep = red
    get.side_effect = [error("fallo temporal"), respuesta(200, {"ok": True})]
    assert api_cliente.obtener_clima(40.4, -3.7, "Sol") == {"ok": True}
    assert get.call_count == 2
    sleep.assert_called_once_with(1)


def test_otro_error_de_requests_no_reintenta(red):
    get, sleep = red
    get.side_effect = requests.exceptions.RequestException("fallo definitivo")
    assert api_cliente.obtener_clima(40.4, -3.7, "Sol") is None
    assert get.call_count == 1
    sleep.assert_not_called()
