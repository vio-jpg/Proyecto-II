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