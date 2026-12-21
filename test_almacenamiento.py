import json

import pytest

from almacenamiento import cargar_datos, guardar_datos

BASE = {
    "fecha": "2026-12-18T12:30",
    "barrio": "Sol",
    "temperatura": 8.8,
    "fuente": "Open-Meteo",
}


def test_guarda_registro_nuevo(tmp_path):
    ruta = tmp_path / "datos.json"
    assert guardar_datos(BASE, ruta) is True
    assert cargar_datos(ruta) == [BASE]


def test_no_duplica_el_mismo_registro(tmp_path):
    ruta = tmp_path / "datos.json"
    guardar_datos(BASE, ruta)
    assert guardar_datos(dict(BASE), ruta) is False
    assert len(cargar_datos(ruta)) == 1


def test_mismo_momento_y_barrio_con_otro_valor_es_duplicado(tmp_path):
    ruta = tmp_path / "datos.json"
    guardar_datos(BASE, ruta)
    otro_valor = {**BASE, "temperatura": 9.1}
    assert guardar_datos(otro_valor, ruta) is False
    assert cargar_datos(ruta)[0]["temperatura"] == 8.8


def test_barrio_en_minusculas_cuenta_como_igual(tmp_path):
    ruta = tmp_path / "datos.json"
    guardar_datos(BASE, ruta)
    assert guardar_datos({**BASE, "barrio": "sol"}, ruta) is False


@pytest.mark.parametrize("cambio", [
    {"fecha": "2026-12-18T12:45"},
    {"barrio": "Chueca"},
    {"fuente": "manual"},
])
def test_si_cambia_la_clave_se_guarda(tmp_path, cambio):
    ruta = tmp_path / "datos.json"
    guardar_datos(BASE, ruta)
    assert guardar_datos({**BASE, **cambio}, ruta) is True
    assert len(cargar_datos(ruta)) == 2


def test_archivo_vacio_se_trata_como_lista_vacia(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text("", encoding="utf-8")
    assert cargar_datos(ruta) == []
    assert guardar_datos(BASE, ruta) is True


def test_json_corrupto_no_se_sobrescribe(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text('[{"fecha": "2026-12-18T12:30"', encoding="utf-8")
    contenido_antes = ruta.read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        guardar_datos(BASE, ruta)
    assert ruta.read_text(encoding="utf-8") == contenido_antes


def test_json_que_no_es_lista_da_error(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text(json.dumps({"a": 1}), encoding="utf-8")
    with pytest.raises(ValueError):
        cargar_datos(ruta)


def test_crea_la_carpeta_si_no_existe(tmp_path):
    ruta = tmp_path / "data" / "datos.json"
    assert guardar_datos(BASE, ruta) is True
    assert ruta.exists()


def test_no_deja_archivo_temporal(tmp_path):
    ruta = tmp_path / "datos.json"
    guardar_datos(BASE, ruta)
    assert [p.name for p in tmp_path.iterdir()] == ["datos.json"]
