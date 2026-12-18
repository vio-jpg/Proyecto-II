import json
from pathlib import Path


RUTA = Path(__file__).resolve().parent / "data" / "datos_meteorologicos.json"


def cargar_datos():

    # Si el archivo no existe, devolvemos una lista vacía
    if not RUTA.exists():
        return []

    # Si el archivo está vacío, devolvemos una lista vacía
    if not RUTA.read_text(encoding="utf-8").strip():
        return []

    # Cargamos los datos existentes
    with open(RUTA, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    # Comprobamos que el JSON contiene una lista
    if not isinstance(datos, list):
        raise ValueError("El JSON debe contener una lista.")

    return datos


def guardar_datos(registro):

    # Creamos la carpeta si no existe
    RUTA.parent.mkdir(parents=True, exist_ok=True)

    datos = cargar_datos()

    # Evitamos duplicados
    if registro in datos:
        print("El registro ya existe.")
        return

    # Añadimos el nuevo registro
    datos.append(registro)

    # Guardamos todos los registros
    with open(RUTA, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)

    print("Registro guardado correctamente.")

    #######################################################

    import json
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


def save_or_update_record(file_path: str, new_record: dict, overwrite: bool = False) -> tuple[bool, bool, list]:
    """Guarda un registro nuevo o actualiza uno existente si overwrite=True.

    Returns:
        tuple[bool, bool, list]: (guardado_exitoso, fue_actualizacion, lista_actualizada)
    """
    records = download(file_path)
    exists = any(
        r["fecha"] == new_record["fecha"] and r["zona"].lower() == new_record["zona"].lower()
        for r in records
    )

    if exists and not overwrite:
        return False, False, records

    if exists and overwrite:
        records = [
            r for r in records
            if not (r["fecha"] == new_record["fecha"] and r["zona"].lower() == new_record["zona"].lower())
        ]

    records.append(new_record)
    save_data(records, file_path)
    return True, exists, records