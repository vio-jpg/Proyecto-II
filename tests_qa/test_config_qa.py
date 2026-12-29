"""Contrato de configuración. No presupone coordenadas administrativas oficiales."""
import math
import pytest
from config import BARRIOS_MADRID


def test_config_no_vacia():
    assert isinstance(BARRIOS_MADRID, dict)
    assert BARRIOS_MADRID


@pytest.mark.parametrize("barrio,coordenadas", BARRIOS_MADRID.items())
def test_ubicacion(barrio, coordenadas):
    assert isinstance(barrio, str) and barrio.strip()
    assert len(coordenadas) == 2
    lat, lon = coordenadas
    assert all(type(v) in (int, float) and math.isfinite(v) for v in coordenadas)
    assert -90 <= lat <= 90 and -180 <= lon <= 180


def test_nombres_no_ambiguos():
    nombres = [barrio.strip().casefold() for barrio in BARRIOS_MADRID]
    assert len(nombres) == len(set(nombres))
