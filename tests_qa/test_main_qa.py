"""Puntos de entrada y manejo de errores del menú."""
import logging
import runpy
import pytest
import main


def test_menu_espacios_y_salida(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: " 2 ")
    main.start_app()
    assert "Hasta pronto" in capsys.readouterr().out


@pytest.mark.parametrize("error,texto,nivel", [
    (KeyboardInterrupt, "Ejecución interrumpida", logging.WARNING),
    (RuntimeError("fallo simulado"), "error inesperado", logging.ERROR),
])
def test_punto_entrada_gestiona_excepcion(monkeypatch, capsys, caplog, error, texto, nivel):
    def entrada(_):
        raise error
    monkeypatch.setattr("builtins.input", entrada)
    with caplog.at_level(logging.INFO, logger="clim_app"):
        runpy.run_module("main", run_name="__main__")
    assert texto in capsys.readouterr().out
    assert any(r.levelno == nivel for r in caplog.records)


def test_punto_entrada_salida_normal(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "2")
    runpy.run_module("main", run_name="__main__")
    assert "Hasta pronto" in capsys.readouterr().out
