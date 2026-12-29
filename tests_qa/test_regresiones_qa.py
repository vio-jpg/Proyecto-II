"""Defectos detectados en main. XFAIL estricto: no son pruebas superadas.

Al corregir un defecto, XPASS falla para recordar que debe retirarse la marca.
"""
import logging
from unittest.mock import Mock
import pytest
import requests
import api_cliente
import almacenamiento
import ingesta
from alertas import evaluate_alerts
from normalizacion import normalizar_datos
from estadistica import calculate_indicator_metrics


def datos_api():
    return {"latitude": 40.4, "longitude": -3.7, "current": {
        "time": "2026-12-22T10:30", "temperature_2m": 10,
        "relative_humidity_2m": 60, "wind_speed_10m": 10, "precipitation": 0}}


@pytest.mark.xfail(strict=True, reason="QA-01: se convierten booleanos y no finitos a float")
@pytest.mark.parametrize("valor", [True, float("nan"), float("inf"), "-inf"])
def test_normalizacion_rechaza_valores_no_numericos_o_no_finitos(valor):
    datos = datos_api()
    datos["current"]["temperature_2m"] = valor
    assert normalizar_datos(datos, "Sol")["temperatura"] is None


@pytest.mark.xfail(strict=True, reason="QA-02: la ingesta no valida rangos antes de guardar")
@pytest.mark.parametrize("campo,valor", [
    ("relative_humidity_2m", 120),
    ("wind_speed_10m", -1),
    ("precipitation", -1),
    ("temperature_2m", 70),
])
def test_ingesta_no_persiste_medicion_imposible(monkeypatch, campo, valor):
    datos = datos_api()
    datos["current"][campo] = valor
    guardar = Mock(return_value=True)
    monkeypatch.setattr(ingesta, "BARRIOS_MADRID", {"Sol": (40.4, -3.7)})
    monkeypatch.setattr(ingesta, "obtener_clima", lambda *a, **k: datos)
    monkeypatch.setattr(ingesta, "guardar_datos", guardar)
    monkeypatch.setattr(ingesta.time, "sleep", lambda _: None)
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["errores"] == 1
    guardar.assert_not_called()


@pytest.mark.xfail(strict=True, reason="QA-03: current no-dict causa AttributeError y aborta")
def test_respuesta_malformada_no_interrumpe_las_demas_zonas(monkeypatch):
    zonas = {"Sol": (40.4, -3.7), "Retiro": (40.41, -3.68)}
    guardar = Mock(return_value=True)
    monkeypatch.setattr(ingesta, "BARRIOS_MADRID", zonas)
    monkeypatch.setattr(ingesta, "obtener_clima", Mock(side_effect=[
        {"current": "formato incorrecto"}, datos_api()]))
    monkeypatch.setattr(ingesta, "guardar_datos", guardar)
    monkeypatch.setattr(ingesta.time, "sleep", lambda _: None)
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["errores"] == 1 and resumen["guardados"] == 1
    assert guardar.call_args.args[0]["barrio"] == "Retiro"


@pytest.mark.xfail(strict=True, reason="QA-04: ingesta no pasa el barrio al cliente para el log")
def test_ingesta_identifica_zona_en_log(monkeypatch, caplog):
    monkeypatch.setattr(ingesta, "BARRIOS_MADRID", {"Sol": (40.4, -3.7)})
    r = Mock(status_code=200)
    r.json.return_value = datos_api()
    monkeypatch.setattr(api_cliente.requests, "get", Mock(return_value=r))
    monkeypatch.setattr(ingesta, "guardar_datos", Mock(return_value=True))
    monkeypatch.setattr(ingesta.time, "sleep", lambda _: None)
    with caplog.at_level(logging.INFO, logger="clim_app"):
        ingesta.ejecutar_ingesta()
    assert any('PETICION barrio="Sol"' in x.getMessage() for x in caplog.records)


@pytest.mark.xfail(strict=True, reason="QA-05: se registra OK antes de decodificar el JSON")
def test_json_api_invalido_no_se_registra_como_exito(monkeypatch, caplog):
    r = Mock(status_code=200)
    r.json.side_effect = requests.exceptions.JSONDecodeError("JSON inválido", "", 0)
    monkeypatch.setattr(api_cliente.requests, "get", Mock(return_value=r))
    with caplog.at_level(logging.INFO, logger="clim_app"):
        assert api_cliente.obtener_clima(40.4, -3.7, "Sol") is None
    peticiones = [x.getMessage() for x in caplog.records if x.getMessage().startswith("PETICION")]
    assert len(peticiones) == 1 and "resultado=FALLO" in peticiones[0]


@pytest.mark.xfail(strict=True, reason="QA-06: alertas lee zona, pero la ingesta utiliza barrio")
def test_alerta_de_registro_automatico_identifica_barrio(caplog):
    registro = normalizar_datos(datos_api(), "Sol")
    registro["temperatura"] = 40
    with caplog.at_level(logging.WARNING, logger="clim_app"):
        evaluate_alerts(registro)
    assert any("en Sol (" in r.getMessage() for r in caplog.records)


@pytest.mark.xfail(strict=True, reason="QA-07: una lista JSON con elementos no-dict se acepta")
def test_historico_rechaza_elementos_invalidos_sin_pisar_archivo(tmp_path):
    ruta = tmp_path / "historico.json"
    ruta.write_text("[42]", encoding="utf-8")
    with pytest.raises(ValueError):
        almacenamiento.guardar_datos({"barrio": "Sol", "fecha": "2026-12-22"}, ruta)
    assert ruta.read_text(encoding="utf-8") == "[42]"


@pytest.mark.xfail(strict=True, reason="QA-08: estadísticas no tolera nulos admitidos por normalización")
def test_estadistica_omite_nulos():
    # Contrato propuesto: ignorar valores faltantes y contar solo los numéricos.
    registros = [{"temperatura": 10}, {"temperatura": None}, {"temperatura": 20}]
    assert calculate_indicator_metrics(registros, "temperatura") == {
        "min": 10, "max": 20, "avg": 15, "total_records": 2}
