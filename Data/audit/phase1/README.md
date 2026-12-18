# Fase 1 del benchmark GPCR · 18/12/2026

El piloto local reúne 316 secuencias humanas en 15 paneles. El manifest y el inventario están en `GPCRdb/sequences/`. Los 284 registros históricos conservan panel, orden, identificador y aminoácidos. Los seis paneles nuevos contienen 32 candidatos procedentes de fichas de GPCRdb.

La instalación retiró 85 rutas de datos reducidos de `GPCRdb`, incluidos siete archivos de listas para mTM-align. `retired_paths.csv` identifica esas rutas y los dos scripts históricos retirados. Se eliminaron 78 filas reducidas del índice consolidado de baselines y se conservaron 102 filas de paneles completos. La etiqueta `v1.0.0` apunta a `75287f1da907248aa29b8fb5adf17a4c63891797` y permite recuperar los materiales originales. `Tests/` conserva los resultados de ejecución históricos.

## Reproducción

El ZIP original `Fase1_GPCR_DIB.zip` tiene SHA-256 `0dd9192378e20a7f854d111a1c3a8696d66045b4b4bc66d5439112c86c1418ae`. Se verificaron sus 22 hashes y se reprodujeron los 18 archivos de salida de `audit.py`. La ejecución usó Python 3.13 y `-X utf8`. Los FASTA generados en Windows se compararon tras normalizar los finales de línea a LF.

Para repetir el cálculo, exportar la etiqueta `v1.0.0` a un directorio temporal. Copiar `audit.py`, `models.tsv` y `pages.tsv` a otro directorio temporal y ejecutar `python -X utf8 audit.py <ruta-al-checkout-v1.0.0>`. El script lee explícitamente los subconjuntos de la versión histórica. Los resultados se escriben junto al script.

`manifest.csv` de esta carpeta documenta el cruce de identificadores y el estado de revisión. `historical.csv` y `representation.csv` registran la composición original y las diferencias de representación. `SHA256SUMS` registra hashes con finales de línea LF, relativos a `GPCRdb/`. Si Git cambia los finales de línea al hacer checkout, normalizarlos a LF antes de verificar.

`models.tsv` procede de la tabla de modelos de GPCRdb consultada el 18/12/2026. `pages.tsv` conserva las secuencias recuperadas de las fichas. La fecha UTC de captura original de las fichas y una versión común de la API siguen pendientes de verificación. [Tabla de modelos de GPCRdb](https://gpcrdb.org/structure/homology_models/).

## Pendientes

- R1-M1. Conciliar la jerarquía humana completa con una extracción versionada, verificar identificadores e isoformas o discrepancias de secuencia y justificar el alcance de Orphan A, O1, O2, V1 y las entradas sin clasificar. Los 76 candidatos de Orphan A siguen en revisión.
- R1-M2. Documentar el cambio en el manuscrito y la respuesta editorial. La versión histórica mantiene los paneles reducidos y sus 133 registros.
- Completar auditoría estructural, estados de activación, cobertura, topología y referencias GPCRdb antes de congelar el benchmark para Transept.
