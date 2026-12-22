"""Menú principal de la app climática Meteo."""

from ingesta import ejecutar_ingesta
from logger import logger


def lanzar_ingesta():
    """Lanza la ingesta automática y muestra un resumen al terminar."""
    print("\n--- INGESTA AUTOMÁTICA ---")
    print("Consultando Open-Meteo para todos los barrios...\n")

    resumen = ejecutar_ingesta()

    print("\n📊 Resumen de la ingesta:")
    print(f"   Guardados:         {resumen['guardados']}")
    print(f"   Ya existían:       {resumen['duplicados']}")
    print(f"   Desde caché:       {resumen['cache']}")
    print(f"   Sin datos:         {resumen['sin_datos']}")
    print(f"   Errores:           {resumen['errores']}")
    print("\nWeather data by Open-Meteo.com (https://open-meteo.com/)")

    input("\nPulsa Enter para volver al menú...")


def start_app():
    """Muestra el menú principal y repite hasta que se elija Salir."""
    logger.info("Aplicación climática iniciada.")

    while True:
        print("\n==============================")
        print("  APP CLIMÁTICA AYUNTAMIENTO  ")
        print("==============================")
        print("1. Ingesta automática")
        print("2. Salir")

        opcion = input("\nElige una opción (1-2): ").strip()

        if opcion == "1":
            lanzar_ingesta()
        elif opcion == "2":
            print("👋 Cerrando aplicación. ¡Hasta pronto!")
            logger.info("Aplicación climática cerrada por el usuario.")
            break
        else:
            print("❌ Opción no válida. Escribe 1 o 2.")


if __name__ == "__main__":
    try:
        start_app()
    except KeyboardInterrupt:
        logger.warning("Aplicación interrumpida manualmente por el usuario (Ctrl + C).")
        print("\n👋 Ejecución interrumpida.")
    except Exception as error:
        logger.error(f"Error inesperado en la aplicación: {error}", exc_info=True)
        print("❌ Ocurrió un error inesperado. Revisa logs/clim_app.log para más detalles.")

