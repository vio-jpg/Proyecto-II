import logging
import re

import pytest
import requests

import api_cliente
from logger import registrar_peticion


class RespuestaFalsa:
    """Imita una respuesta de requests con el código HTTP que queramos."""

    def __init__(self, codigo, datos=None):
        self.status_code = codigo
        self._datos = datos if datos is not None else {"current": {}}

    def json(self):
        return self._datos


def fingir_get(monkeypatch, *resultados):
    """Hace que requests.get devuelva (o lance) cada resultado, en orden."""
    pendientes = list(resultados)

    def falso_get(*args, **kwargs):
        resultado = pendientes.pop(0)
        if isinstance(resultado, Exception):
            raise resultado
        return resultado

    monkeypatch.setattr(api_cliente.requests, "get", falso_get)
    monkeypatch.setattr(api_cliente.time, "sleep", lambda segundos: None)


def lineas_peticion(caplog):
    """Devuelve los registros del log que empiezan por PETICION."""
    return [r for r in caplog.records if r.getMessage().startswith("PETICION")]


def test_formato_de_una_peticion_correcta(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Las Tablas", 1, 200, 0.3126, exito=True)
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.INFO
    assert registro.getMessage() == (
        'PETICION barrio="Las Tablas" intento=1 codigo=200 '
        "latencia_ms=313 resultado=OK"
    )


def test_formato_de_un_fallo_sin_respuesta(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Sol", 2, None, 10.0, exito=False,
                           reintentable=True, detalle="sin conexión")
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.WARNING
    assert 'codigo=- ' in registro.getMessage()
    assert registro.getMessage().endswith('resultado=FALLO detalle="sin conexión"')


def test_fallo_definitivo_se_registra_como_error(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Sol", 1, 404, 0.1, exito=False, detalle="no encontrado")
    assert lineas_peticion(caplog)[0].levelno == logging.ERROR


def test_peticion_correcta_deja_una_linea(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is not None
    (registro,) = lineas_peticion(caplog)
    mensaje = registro.getMessage()
    assert 'barrio="Sol"' in mensaje
    assert "intento=1" in mensaje
    assert "codigo=200" in mensaje
    assert re.search(r"latencia_ms=\d+", mensaje)
    assert "resultado=OK" in mensaje


def test_503_se_reintenta_y_cada_intento_queda_en_el_log(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(503), RespuestaFalsa(503), RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is not None
    mensajes = [r.getMessage() for r in lineas_peticion(caplog)]
    assert len(mensajes) == 3
    assert "intento=1 codigo=503" in mensajes[0] and "resultado=FALLO" in mensajes[0]
    assert "intento=2 codigo=503" in mensajes[1]
    assert "intento=3 codigo=200" in mensajes[2] and "resultado=OK" in mensajes[2]


def test_404_no_se_reintenta(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(404))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is None
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.ERROR
    assert "codigo=404" in registro.getMessage()


def test_timeout_en_los_tres_intentos(monkeypatch, caplog):
    fingir_get(monkeypatch, *[requests.exceptions.Timeout() for _ in range(3)])
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is None
    mensajes = [r.getMessage() for r in lineas_peticion(caplog)]
    assert len(mensajes) == 3
    assert all("codigo=-" in m and 'detalle="tiempo de espera agotado"' in m
               for m in mensajes)
    assert any("Se agotaron los tres intentos" in r.getMessage()
               for r in caplog.records)


def test_error_de_conexion_se_registra(monkeypatch, caplog):
    fingir_get(monkeypatch, *[requests.exceptions.ConnectionError() for _ in range(3)])
    with caplog.at_level(logging.INFO, logger="clim_app"):
        assert api_cliente.obtener_clima(40.4, -3.7, "Sol") is None
    assert 'detalle="sin conexión"' in lineas_peticion(caplog)[0].getMessage()


def test_la_api_no_necesita_el_nombre_del_barrio(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        api_cliente.obtener_clima(40.4, -3.7)
    assert 'barrio="desconocido"' in lineas_peticion(caplog)[0].getMessage()import logging
import re

import pytest
import requests

import api_cliente
from logger import registrar_peticion


class RespuestaFalsa:
    """Imita una respuesta de requests con el código HTTP que queramos."""

    def __init__(self, codigo, datos=None):
        self.status_code = codigo
        self._datos = datos if datos is not None else {"current": {}}

    def json(self):
        return self._datos


def fingir_get(monkeypatch, *resultados):
    """Hace que requests.get devuelva (o lance) cada resultado, en orden."""
    pendientes = list(resultados)

    def falso_get(*args, **kwargs):
        resultado = pendientes.pop(0)
        if isinstance(resultado, Exception):
            raise resultado
        return resultado

    monkeypatch.setattr(api_cliente.requests, "get", falso_get)
    monkeypatch.setattr(api_cliente.time, "sleep", lambda segundos: None)


def lineas_peticion(caplog):
    """Devuelve los registros del log que empiezan por PETICION."""
    return [r for r in caplog.records if r.getMessage().startswith("PETICION")]


def test_formato_de_una_peticion_correcta(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Las Tablas", 1, 200, 0.3126, exito=True)
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.INFO
    assert registro.getMessage() == (
        'PETICION barrio="Las Tablas" intento=1 codigo=200 '
        "latencia_ms=313 resultado=OK"
    )


def test_formato_de_un_fallo_sin_respuesta(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Sol", 2, None, 10.0, exito=False,
                           reintentable=True, detalle="sin conexión")
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.WARNING
    assert 'codigo=- ' in registro.getMessage()
    assert registro.getMessage().endswith('resultado=FALLO detalle="sin conexión"')


def test_fallo_definitivo_se_registra_como_error(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Sol", 1, 404, 0.1, exito=False, detalle="no encontrado")
    assert lineas_peticion(caplog)[0].levelno == logging.ERROR


def test_peticion_correcta_deja_una_linea(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is not None
    (registro,) = lineas_peticion(caplog)
    mensaje = registro.getMessage()
    assert 'barrio="Sol"' in mensaje
    assert "intento=1" in mensaje
    assert "codigo=200" in mensaje
    assert re.search(r"latencia_ms=\d+", mensaje)
    assert "resultado=OK" in mensaje


def test_503_se_reintenta_y_cada_intento_queda_en_el_log(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(503), RespuestaFalsa(503), RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is not None
    mensajes = [r.getMessage() for r in lineas_peticion(caplog)]
    assert len(mensajes) == 3
    assert "intento=1 codigo=503" in mensajes[0] and "resultado=FALLO" in mensajes[0]
    assert "intento=2 codigo=503" in mensajes[1]
    assert "intento=3 codigo=200" in mensajes[2] and "resultado=OK" in mensajes[2]


def test_404_no_se_reintenta(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(404))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is None
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.ERROR
    assert "codigo=404" in registro.getMessage()


def test_timeout_en_los_tres_intentos(monkeypatch, caplog):
    fingir_get(monkeypatch, *[requests.exceptions.Timeout() for _ in range(3)])
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is None
    mensajes = [r.getMessage() for r in lineas_peticion(caplog)]
    assert len(mensajes) == 3
    assert all("codigo=-" in m and 'detalle="tiempo de espera agotado"' in m
               for m in mensajes)
    assert any("Se agotaron los tres intentos" in r.getMessage()
               for r in caplog.records)


def test_error_de_conexion_se_registra(monkeypatch, caplog):
    fingir_get(monkeypatch, *[requests.exceptions.ConnectionError() for _ in range(3)])
    with caplog.at_level(logging.INFO, logger="clim_app"):
        assert api_cliente.obtener_clima(40.4, -3.7, "Sol") is None
    assert 'detalle="sin conexión"' in lineas_peticion(caplog)[0].getMessage()


def test_la_api_no_necesita_el_nombre_del_barrio(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        api_cliente.obtener_clima(40.4, -3.7)
    assert 'barrio="desconocido"' in lineas_peticion(caplog)[0].getMessage()import logging
import re

import pytest
import requests

import api_cliente
from logger import registrar_peticion


class RespuestaFalsa:
    """Imita una respuesta de requests con el código HTTP que queramos."""

    def __init__(self, codigo, datos=None):
        self.status_code = codigo
        self._datos = datos if datos is not None else {"current": {}}

    def json(self):
        return self._datos


def fingir_get(monkeypatch, *resultados):
    """Hace que requests.get devuelva (o lance) cada resultado, en orden."""
    pendientes = list(resultados)

    def falso_get(*args, **kwargs):
        resultado = pendientes.pop(0)
        if isinstance(resultado, Exception):
            raise resultado
        return resultado

    monkeypatch.setattr(api_cliente.requests, "get", falso_get)
    monkeypatch.setattr(api_cliente.time, "sleep", lambda segundos: None)


def lineas_peticion(caplog):
    """Devuelve los registros del log que empiezan por PETICION."""
    return [r for r in caplog.records if r.getMessage().startswith("PETICION")]


def test_formato_de_una_peticion_correcta(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Las Tablas", 1, 200, 0.3126, exito=True)
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.INFO
    assert registro.getMessage() == (
        'PETICION barrio="Las Tablas" intento=1 codigo=200 '
        "latencia_ms=313 resultado=OK"
    )


def test_formato_de_un_fallo_sin_respuesta(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Sol", 2, None, 10.0, exito=False,
                           reintentable=True, detalle="sin conexión")
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.WARNING
    assert 'codigo=- ' in registro.getMessage()
    assert registro.getMessage().endswith('resultado=FALLO detalle="sin conexión"')


def test_fallo_definitivo_se_registra_como_error(caplog):
    with caplog.at_level(logging.INFO, logger="clim_app"):
        registrar_peticion("Sol", 1, 404, 0.1, exito=False, detalle="no encontrado")
    assert lineas_peticion(caplog)[0].levelno == logging.ERROR


def test_peticion_correcta_deja_una_linea(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is not None
    (registro,) = lineas_peticion(caplog)
    mensaje = registro.getMessage()
    assert 'barrio="Sol"' in mensaje
    assert "intento=1" in mensaje
    assert "codigo=200" in mensaje
    assert re.search(r"latencia_ms=\d+", mensaje)
    assert "resultado=OK" in mensaje


def test_503_se_reintenta_y_cada_intento_queda_en_el_log(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(503), RespuestaFalsa(503), RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is not None
    mensajes = [r.getMessage() for r in lineas_peticion(caplog)]
    assert len(mensajes) == 3
    assert "intento=1 codigo=503" in mensajes[0] and "resultado=FALLO" in mensajes[0]
    assert "intento=2 codigo=503" in mensajes[1]
    assert "intento=3 codigo=200" in mensajes[2] and "resultado=OK" in mensajes[2]


def test_404_no_se_reintenta(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(404))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is None
    (registro,) = lineas_peticion(caplog)
    assert registro.levelno == logging.ERROR
    assert "codigo=404" in registro.getMessage()


def test_timeout_en_los_tres_intentos(monkeypatch, caplog):
    fingir_get(monkeypatch, *[requests.exceptions.Timeout() for _ in range(3)])
    with caplog.at_level(logging.INFO, logger="clim_app"):
        datos = api_cliente.obtener_clima(40.4, -3.7, "Sol")
    assert datos is None
    mensajes = [r.getMessage() for r in lineas_peticion(caplog)]
    assert len(mensajes) == 3
    assert all("codigo=-" in m and 'detalle="tiempo de espera agotado"' in m
               for m in mensajes)
    assert any("Se agotaron los tres intentos" in r.getMessage()
               for r in caplog.records)


def test_error_de_conexion_se_registra(monkeypatch, caplog):
    fingir_get(monkeypatch, *[requests.exceptions.ConnectionError() for _ in range(3)])
    with caplog.at_level(logging.INFO, logger="clim_app"):
        assert api_cliente.obtener_clima(40.4, -3.7, "Sol") is None
    assert 'detalle="sin conexión"' in lineas_peticion(caplog)[0].getMessage()


def test_la_api_no_necesita_el_nombre_del_barrio(monkeypatch, caplog):
    fingir_get(monkeypatch, RespuestaFalsa(200))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        api_cliente.obtener_clima(40.4, -3.7)
    assert 'barrio="desconocido"' in lineas_peticion(caplog)[0].getMessage()
