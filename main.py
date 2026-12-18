# Importamos las funciones de lectura y escritura desde el módulo store.py
from store import download, save_data
from stats import calculate_full_summary, display_console_summary

# Importamos las funciones de validación y comprobación de duplicados desde validations.py
from validations import (
    is_duplicate,
    get_valid_date,
    get_valid_zone,
    get_valid_temperature,
    get_valid_humidity,
    get_valid_wind,
    get_valid_rain
)
# Importamos la clase date del módulo nativo datetime para obtener la fecha actual
from datetime import date
from alerts import evaluate_alerts
# Importamos el logger centralizado para dejar trazabilidad de los registros guardados
from logger import logger


path_file = "data/mock_real.json"

# Definimos la función principal para registrar una nueva medición climática
def register():
    # Imprimimos el encabezado de la sección en la terminal
    print("\n--- FORMULARIO DE REGISTRO ---")

    # Leemos el estado inicial del JSON
    mock = download(path_file)
    # Mostramos cuántos registros existen antes de añadir el nuevo
    print(f"📊 Estado antes del registro: Hay {len(mock)} registros guardados.")

   # Pedimos la fecha o tomamos la de hoy si pulsa Enter
    date_app = get_valid_date()
    print(f"📅 Captura de datos para la fecha: {date_app}")


    # Mostramos el menú de estaciones de Madrid y obtenemos la elegida
    zone = get_valid_zone()

    # Variable para recordar si estamos actualizando o creando uno nuevo
    is_update = False

    # Verificamos si ya existe un registro para esa misma fecha y estación
    if is_duplicate(mock, date_app, zone):
        # Preguntamos en la misma línea y limpiamos espacios con .strip()
        answer = input(f"⚠️ Registro ya existente, ¿desea reemplazarlo? (s/n): ").strip().lower()
        if answer == "s":
            # Eliminamos el registro existente
            mock = [reg for reg in mock if not (reg["fecha"] == date_app and reg["zona"] == zone)]
            # Marcamos que estamos actualizando un registro existente
            is_update = True
        # Si no escribe 's', cancelamos y salimos sin guardar nada
        else:
            return False
    else:
        print(f"✅ Estación '{zone}'. Introduce los datos:")

    # Pedimos y validamos cada medición numérica
    temperature = get_valid_temperature()
    humidity = get_valid_humidity()
    wind = get_valid_wind()
    rain = get_valid_rain()
    
    

    # Mostramos un resumen de los datos introducidos antes de guardarlos
    print(f"\n📋 Informe: {date_app} | {zone} | {temperature}ºC | {humidity}% | {wind} km/h | {rain} mm")

    # Construimos el diccionario con el nuevo registro (manteniendo claves compatibles con el JSON)
    new_register = {
        "fecha": date_app, 
        "zona": zone,
        "temperatura": temperature,
        "humedad": humidity,
        "viento": wind,
        "lluvia": rain
    } 

    # Añadimos el nuevo diccionario al final de la lista en memoria RAM
    mock.append(new_register)
    # Volcamos la lista completa actualizada al archivo JSON
    save_data(mock, path_file)
    # Determinamos si la acción fue actualizar un registro existente o guardar uno nuevo
    action = "actualizado" if is_update else "guardado"
    # Registramos en el archivo de log (nivel INFO) los datos válidos que se acaban de guardar
    logger.info(
        f"Registro {action}: Fecha={date_app}, Zona={zone}, "
        f"Temp={temperature}°C, Hum={humidity}%, Viento={wind} km/h, Lluvia={rain} mm"
    )

    # Mostramos el mensaje exacto DESPUÉS de guardar en el archivo
    if is_update:
        # Si estábamos actualizando un registro existente.
        print(f"🔄 Registro actualizado con éxito. Total: {len(mock)} registros guardados.")
    else:
        # Si es un registro nuevo.
        print(f"✅ ¡Nuevo registro guardado! Total: {len(mock)} registros guardados.")

    active_alerts = evaluate_alerts(new_register)
    if active_alerts:
        print("\n🚨 --- ALERTAS METEOROLÓGICAS ACTIVADAS ---")
        for alert in active_alerts:
            print(alert)

    input("\nPulsa Enter para volver al menú...")
    return True


def search():
    print("\n--- CONSULTA POR ESTACIÓN / ZONA ---")

    # Reutilizamos el selector de estaciones para evitar errores al escribir
    zone = get_valid_zone()
    print(f"\n🔍 Buscando histórico de '{zone}'...")

    # Leemos todos los registros del JSON en la variable 'mock'
    mock = download(path_file)
    # Creamos la lista vacía donde guardaremos las coincidencias
    filtered_records = []

    # Recorremos 'mock' (antes ponía 'all_records' y daba error)
    for record in mock:
        # Comparamos contra 'zone' (antes ponía 'selected_zone' y daba error)
        if record["zona"].lower() == zone.lower():
            filtered_records.append(record)

    # Registramos la consulta en el archivo de logs
    logger.info(f"Consulta realizada para la zona '{zone}': {len(filtered_records)} registros encontrados.")

    # Usamos 'filtered_records' para contar y mostrar (antes ponía 'resultados' y daba error)
    if filtered_records:
        print(f"📂 Se encontraron {len(filtered_records)} registros para {zone}:\n")
        for r in filtered_records:
            print(f"📅 {r['fecha']} | 🌡️ {r['temperatura']}ºC | 💧 {r['humedad']}% | 💨 {r['viento']} km/h | 🌧️ {r['lluvia']} mm")
    else:
        print(f"ℹ️ No hay registros guardados todavía para '{zone}'.")



def show_statistics():
    print("\n--- ESTADÍSTICAS CLIMÁTICAS ---")

    # Cargamos todos los registros almacenados en el JSON
    mock = download(path_file)

    # Si el archivo está vacío, avisamos y volvemos al menú sin hacer cálculos
    if not mock:
        print("ℹ️ No hay registros guardados todavía para calcular estadísticas.")
        input("\nPulsa Enter para volver al menú...")
        return

    # Preguntamos al usuario si quiere el resumen global o filtrado por una zona concreta
    print("1. Estadísticas globales (todas las estaciones)")
    print("2. Estadísticas por estación / zona")
    sub_option = input("\nElige el alcance de las estadísticas (1-2): ").strip()

    if sub_option == "1":
        # Calculamos las métricas sobre toda la lista completa
        summary = calculate_full_summary(mock)
        display_console_summary("Todas las estaciones (Global)", summary)
        logger.info(f"Estadísticas globales consultadas ({len(mock)} registros analizados).")

    elif sub_option == "2":
        # Reutilizamos el selector validado de zonas
        zone = get_valid_zone()
        # Filtramos los registros que pertenecen a esa zona
        filtered_records = [r for r in mock if r["zona"].lower() == zone.lower()]

        if filtered_records:
            summary = calculate_full_summary(filtered_records)
            display_console_summary(f"Zona {zone}", summary)
            logger.info(f"Estadísticas consultadas para '{zone}' ({len(filtered_records)} registros).")
        else:
            print(f"ℹ️ No hay registros guardados todavía para '{zone}'.")

    else:
        print("❌ Opción no válida. Volviendo al menú principal...")

    input("\nPulsa Enter para volver al menú...")



# Definimos la función que controla el menú principal de la aplicación
def start_app():
    # Registramos en el archivo de log (nivel INFO) que se ha iniciado la aplicación
    logger.info("Aplicación climática iniciada.")

    # Este bucle mantiene el programa vivo hasta que el usuario elija Salir
    while True:
        # Imprimimos el marco visual y las opciones del menú
        print("\n==============================")
        print("  APP CLIMÁTICA AYUNTAMIENTO  ")
        print("==============================")
        print("1. Registrar nueva medición")
        print("2. Consultar por zona")
        print("3. Consultar estadísticas")
        print("4. Salir")
        
        option = input("\nElige una opción (1-4): ").strip()
        
        # Si elige "1", llamamos a la función de registro
        if option == "1":
            register()
        # Si elige "2", llamamos a la función de consulta por zona
        elif option == "2":
            search()
        # Si elige "3", llamamos a la función de estadísticas
        elif option == "3":
            show_statistics()
        # Si elige "4", despedimos al usuario y ejecutamos 'break' para romper el bucle y salir
        elif option == "4":
            print("👋 Cerrando aplicación. ¡Hasta pronto!")
            # Registramos en el archivo de log (nivel INFO) que el usuario cerró la aplicación
            logger.info("Aplicación climática cerrada por el usuario.")
            break
        # Si escribe cualquier otra cosa, mostramos aviso de error y el bucle repite el menú
        else:
            print("❌ Opción no válida. Por favor, escribe 1, 2 o 3.")


# Comprobamos si este archivo se está ejecutando directamente y arrancamos el programa
if __name__ == "__main__":
    try:
        # Arrancamos la aplicación llamando al menú principal
        start_app()
    except KeyboardInterrupt:
        # Si el usuario fuerza la salida con Ctrl + C, también lo dejamos registrado
        logger.warning("Aplicación interrumpida manualmente por el usuario (Ctrl + C).")
        print("\n👋 Ejecución interrumpida.")
    except Exception as e:
        # Si ocurre cualquier otro error inesperado en todo el programa, queda grabado con traza completa
        logger.error(f"Error inesperado en la aplicación: {e}", exc_info=True)
        print("❌ Ocurrió un error inesperado. Revisa logs/clim_app.log para más detalles.")
