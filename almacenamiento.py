"""Almacenamiento: guarda los registros en un JSON sin duplicarlos."""

import json
import os
from pathlib import Path

RUTA = Path(__file__).resolve().parent / "data" / "datos_meteorologicos.json"


def cargar_datos(ruta=RUTA):
    """Lee el histórico de registros desde un archivo JSON.

    Args:
        ruta (Path | str): Archivo JSON a leer.

    Returns:
        list: Lista de registros. Vacía si el archivo no existe o está vacío.

    Raises:
        ValueError: Si el JSON está corrupto o no contiene una lista.
    """
    ruta = Path(ruta)

    if not ruta.exists():
        return []

    texto = ruta.read_text(encoding="utf-8")
    if not texto.strip():
        return []

    try:
        datos = json.loads(texto)
    except json.JSONDecodeError as error:
        raise ValueError(f"El archivo {ruta.name} está corrupto: {error}") from error

    if not isinstance(datos, list):
        raise ValueError(f"El archivo {ruta.name} debe contener una lista.")

    return datos


def clave_registro(registro):
    """Devuelve lo que identifica a un registro: fecha + barrio + fuente.

    El barrio se pasa a minúsculas para que "Sol" y "sol" cuenten igual.
    """
    return (
        registro.get("fecha"),
        str(registro.get("barrio", "")).lower(),
        registro.get("fuente"),
    )


def es_duplicado(datos, registro):
    """Indica si ya hay en la lista un registro con la misma clave."""
    clave = clave_registro(registro)
    return any(clave_registro(existente) == clave for existente in datos)


def guardar_datos(registro, ruta=RUTA):
    """Añade un registro al JSON, salvo que ya exista.

    Escribe primero en un archivo temporal y luego lo reemplaza, para no
    dejar el histórico a medias si algo falla mientras se escribe.

    #######################################################
    
import os
from logger import logger
path_file = "data/mock_real.json"

def download(path: str = path_file) -> list:
    """Lee el archivo JSON y devuelve una lista de diccionarios."""
    # 1. Si el archivo no existe, devolvemos una lista vacía para evitar errores
    if not os.path.exists(path):
        print(f"❌ No encuentro el archivo. Python busca en: {os.path.abspath(path)}")
        return []
    
    try:
        with open(path, "r", encoding="utf-8") as archivo:
            data = json.load(archivo)
            print(f"✅ Archivo {path} cargado correctamente.")
            return data
    except json.JSONDecodeError:
        # Si el archivo está vacío o corrupto, devolvemos lista vacía
        return []


def save_data(datos: list, path: str) -> None:
    """Guarda la lista actualizada en el JSON y registra errores si falla la escritura."""
    try:
        with open(path, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)
        logger.info(f"Datos persistidos correctamente en {path} (Total: {len(datos)} registros).")
    except Exception as e:
        logger.error(f"Error crítico al guardar datos en {path}: {e}", exc_info=True)
        print("❌ Error técnico al guardar los datos. Revisa logs/clim_app.log.")

    Raises:
        ValueError: Si el JSON existente está corrupto (no se toca el archivo).
    """
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    datos = cargar_datos(ruta)

    if es_duplicado(datos, registro):
        print("El registro ya existe.")
        return False

    datos.append(registro)

    temporal = ruta.with_name(ruta.name + ".tmp")
    with open(temporal, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)
    os.replace(temporal, ruta)

    print("Registro guardado correctamente.")
    return True
