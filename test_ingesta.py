import ingesta
import main

RESPUESTA = {
    "latitude": 40.4,
    "longitude": -3.7,
    "current": {
        "time": "2026-12-22T10:30",
        "temperature_2m": 9.5,
        "relative_humidity_2m": 70,
        "wind_speed_10m": 11.0,
        "precipitation": 0.0,
    },
}


def preparar(monkeypatch, barrios, clima, guardados=None, cache=None):
    """Sustituye lo que usa ingesta por versiones falsas (sin Internet ni JSON real)."""
    guardados = [] if guardados is None else guardados
    monkeypatch.setattr(ingesta, "BARRIOS_MADRID", barrios)
    monkeypatch.setattr(ingesta, "obtener_clima", clima)
    monkeypatch.setattr(ingesta, "guardar_datos",
                        lambda registro: guardados.append(registro) or True)
    monkeypatch.setattr(ingesta, "obtener_ultimo_registro", lambda barrio: cache)
    monkeypatch.setattr(ingesta.time, "sleep", lambda segundos: None)
    return guardados


def test_ingesta_guarda_un_registro_por_barrio(monkeypatch):
    barrios = {"Sol": (40.4, -3.7), "Retiro": (40.41, -3.68)}
    guardados = preparar(monkeypatch, barrios, lambda lat, lon: RESPUESTA)
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["guardados"] == 2
    assert [r["barrio"] for r in guardados] == ["Sol", "Retiro"]


def test_ingesta_cuenta_los_duplicados(monkeypatch):
    preparar(monkeypatch, {"Sol": (40.4, -3.7)}, lambda lat, lon: RESPUESTA)
    monkeypatch.setattr(ingesta, "guardar_datos", lambda registro: False)
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["duplicados"] == 1
    assert resumen["guardados"] == 0


def test_sin_conexion_usa_la_cache(monkeypatch):
    ultimo = {"fecha": "2026-12-21T10:30", "barrio": "Sol", "temperatura": 7.0}
    guardados = preparar(monkeypatch, {"Sol": (40.4, -3.7)},
                         lambda lat, lon: None, cache=ultimo)
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["cache"] == 1
    assert guardados == []


def test_sin_conexion_y_sin_datos_no_se_rompe(monkeypatch):
    preparar(monkeypatch, {"Sol": (40.4, -3.7)}, lambda lat, lon: None, cache=None)
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["sin_datos"] == 1


def test_historico_corrupto_detiene_la_ingesta(monkeypatch):
    barrios = {"Sol": (40.4, -3.7), "Retiro": (40.41, -3.68)}
    llamadas = []

    def clima(lat, lon):
        llamadas.append((lat, lon))
        return RESPUESTA

    preparar(monkeypatch, barrios, clima)

    def guardar_roto(registro):
        raise ValueError("El archivo datos.json está corrupto")

    monkeypatch.setattr(ingesta, "guardar_datos", guardar_roto)
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["errores"] == 1
    assert len(llamadas) == 1          # no sigue con el segundo barrio


def test_respuesta_vacia_no_se_guarda(monkeypatch):
    guardados = preparar(monkeypatch, {"Sol": (40.4, -3.7)}, lambda lat, lon: {})
    resumen = ingesta.ejecutar_ingesta()
    assert resumen["errores"] == 1
    assert guardados == []


def test_menu_lanza_la_ingesta_y_sale(monkeypatch, capsys):
    llamadas = []
    resumen = {"guardados": 3, "duplicados": 0, "cache": 0, "sin_datos": 0, "errores": 0}
    monkeypatch.setattr(main, "ejecutar_ingesta",
                        lambda: llamadas.append(1) or resumen)
    respuestas = iter(["1", "", "2"])           # opción 1, Enter, salir
    monkeypatch.setattr("builtins.input", lambda texto="": next(respuestas))
    main.start_app()
    salida = capsys.readouterr().out
    assert len(llamadas) == 1
    assert "Guardados:         3" in salida
    assert "Open-Meteo.com" in salida


def test_menu_rechaza_opcion_no_valida(monkeypatch, capsys):
    respuestas = iter(["9", "2"])
    monkeypatch.setattr("builtins.input", lambda texto="": next(respuestas))
    main.start_app()
    assert "Opción no válida" in capsys.readouterr().out
