"""Protecciones comunes de las pruebas nuevas."""
import logging
import pytest
import requests


@pytest.fixture(autouse=True)
def sin_red_ni_escritura_de_logs(monkeypatch):
    """Los tests QA no deben contactar la API ni añadir líneas al log real."""
    def denegar_red(*args, **kwargs):
        pytest.fail("Petición HTTP real: usa un mock")
    monkeypatch.setattr(requests.sessions.Session, "request", denegar_red)
    logger = logging.getLogger("clim_app")
    manejadores = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
    for manejador in manejadores:
        logger.removeHandler(manejador)
    try:
        yield
    finally:
        for manejador in manejadores:
            logger.addHandler(manejador)
