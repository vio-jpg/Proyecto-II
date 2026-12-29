# Proyecto II — Auditoría de pruebas

**Referencia analizada:** rama pública `main`, commit `9b777a23281bb9200489946fae469bcc8f9aa521` (22/12/2026); revisión realizada 29/12/2026.

## Resultados reproducidos

- Batería inicial: 32 pruebas superadas; cobertura conjunta de líneas y ramas: 48 %.
- Batería ampliada: 138 superadas, 14 XFAIL estrictos, 0 fallos inesperados (152 casos).
- Aportación: 106 pruebas adicionales superadas y 14 casos de regresión que evidencian 8 defectos o incompatibilidades.
- 343 de 343 sentencias ejecutadas. Cobertura conjunta de líneas y ramas: 99 % (una rama del guardado de manejadores de logger queda sin cubrir).
- Entorno de comprobación: Linux, Python 3.12.16, pytest 9.2.0, requests 2.34.2, pytest-cov 7.1.0.
- Una advertencia de depreciación procedente del plugin anyio preinstalado, no de la aplicación.

No se modificaron los archivos de producción, los tests originales ni los 60 registros del histórico. No se realizaron peticiones meteorológicas reales: las llamadas HTTP se simulan; las pruebas de integración escriben en un histórico temporal. La cobertura no garantiza ausencia de defectos ni sustituye una prueba real de disponibilidad del proveedor.

## Cobertura por módulo

| Módulo | Antes | Después |
|---|---:|---:|
| alertas.py | 0 % | 100 % |
| almacenamiento.py | 84 % | 100 % |
| api_cliente.py | 77 % | 100 % |
| config.py | 100 % | 100 % |
| estadistica.py | 0 % | 100 % |
| ingesta.py | 93 % | 100 % |
| logger.py | 96 % | 96 % |
| main.py | 80 % | 100 % |
| normalizacion.py | 75 % | 100 % |
| validaciones.py | 0 % | 100 % |
| **Total (líneas y ramas)** | **48 %** | **99 %** |

## Archivos de pruebas incorporados

- test_config_qa.py: configuración y coordenadas de cada punto (incluye 20 casos parametrizados).
- test_alertas_qa.py: límites, ausencia de alertas, alertas simultáneas y logging.
- test_estadistica_qa.py: mínimos, máximos, medias, redondeo, resumen y consola.
- test_validaciones_qa.py: entradas de usuario, límites inclusivos, fechas, duplicados, valores inválidos y reintentos.
- test_api_qa.py: URL y parámetros de petición, HTTP 401/403/404/429/500/503, timeouts, errores de red y backoff 1/2 s.
- test_normalizacion_qa.py: esquema, tipos, conversiones, nulos y preservación de la entrada.
- test_almacenamiento_qa.py: archivo inexistente, espacios, recuperación de caché y preservación del histórico ante fallo de escritura.
- test_main_qa.py: menú y manejo de excepciones.
- test_integracion_qa.py: API simulada + normalizador + persistencia real en JSON temporal + duplicados + caché + histórico corrupto.
- test_regresiones_qa.py: defectos detectados (XFAIL estricto).
- conftest.py: evita peticiones reales y escritura de logs durante las pruebas nuevas.

## Defectos confirmados mediante pruebas

| ID | Prioridad propuesta | Comportamiento observado | Acción recomendada |
|---|---|---|---|
| QA-01 | Alta | La normalización convierte True en 1.0 y admite NaN e infinito. | Rechazar booleanos y valores no finitos. |
| QA-02 | Alta | La ingesta guarda datos fuera de los límites permitidos, como 120 % de humedad y lluvia negativa. | Validar rangos antes de escribir en JSON. |
| QA-03 | Alta | Una respuesta con current no-dict provoca AttributeError y detiene el proceso. | Validar la estructura y aislar el fallo a una zona. |
| QA-04 | Media | Las peticiones de ingesta quedan con barrio="desconocido" en el log. | Pasar el nombre del barrio a obtener_clima. |
| QA-05 | Media | Una respuesta HTTP 200 con JSON inválido se registra como OK y luego como FALLO. | Decodificar antes de registrar éxito; dejar una línea por petición. |
| QA-06 | Media | El log de alertas usa zona pero los registros automáticos contienen barrio. | Unificar la identificación manteniendo compatibilidad. |
| QA-07 | Alta | Un histórico JSON como [42] genera AttributeError al detectar duplicados. | Validar que la lista contiene registros dict antes de operar. |
| QA-08 | Alta | Las estadísticas fallan con None, que la normalización admite. | Acordar tratamiento de nulos; propuesta: omitirlos y contar datos disponibles. |

Las 14 pruebas XFAIL no se cuentan como superadas. Se verificaron también con --runxfail, que mostró los 14 fallos reales. Al arreglar un defecto, la marca strict=True provocará XPASS como fallo; retirarla cuando se confirme la corrección. La prioridad es una propuesta para el equipo.

Otros puntos para revisar con el equipo: los límites manuales actuales son viento 0–150 km/h y lluvia 0–500 mm, distintos a los del Proyecto I (250 y 100 respectivamente); los tests respetan la versión actual. El menú solo presenta ingesta y salida: estadísticas y alertas existen como funciones, pero no están integradas en el menú. El enunciado formal no estuvo disponible en la revisión, así que no se certifica el cumplimiento de todos los criterios de entrega.

## Instalación / ejecución

Desde la raíz del proyecto en Ubuntu, extrae el ZIP en esa carpeta (no incluye código de producción ni sobrescribe tests del equipo). Comprueba antes `git status` y crea una rama de pruebas.

```bash
python -m pip install -r requirements-qa.txt
python -m pytest -v tests_qa test_almacenamiento.py test_ingesta.py test_logging.py test_normalizacion.py
```

La ruta explícita evita que versiones antiguas de tests locales (carpeta test/) con nombres repetidos o imports de la API anterior interfieran con la prueba de la versión actual.

Para ver los detalles XFAIL:

```bash
python -m pytest -rxX tests_qa/test_regresiones_qa.py
```

Para medir la cobertura:

```bash
python -m pytest -q tests_qa test_almacenamiento.py test_ingesta.py test_logging.py test_normalizacion.py --cov=alertas --cov=almacenamiento --cov=api_cliente --cov=config --cov=estadistica --cov=ingesta --cov=logger --cov=main --cov=normalizacion --cov=validaciones --cov-branch --cov-report=term-missing
```

Para ver los defectos como fallos normales (debe dar 14 fallos hasta corregirlos):

```bash
python -m pytest --runxfail -v tests_qa/test_regresiones_qa.py
```

## Subir al repositorio

```bash
git status
git switch -c david/tests-qa-completos
git add tests_qa/ INFORME-QA.md requirements-qa.txt
git commit -m "test: ampliar cobertura de módulos y registrar regresiones"
git push -u origin david/tests-qa-completos
```

Crear un Pull Request hacia main. No usar push --force. Verifica que la rama local parta de main y que tus cambios de trabajo estén protegidos antes de crearla.
