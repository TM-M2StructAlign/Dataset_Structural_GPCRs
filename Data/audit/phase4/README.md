# Fase 4 · Piloto técnico de regeneración y puntuación

**Ejecución del 18/12/2026.** Se preparó un piloto de tres receptores de hormonas glucoproteicas de `classA_003`, con idénticas secuencias y topologías en ambas condiciones. En cada condición se usó el modelo de GPCRdb identificado como activo o inactivo. El piloto comprueba el flujo técnico, con los criterios de inclusión del benchmark completo aún pendientes.

| Receptor | Identificador del benchmark | Cα por estado |
| --- | --- | ---: |
| FSHR | `fshr_human` | 695 |
| LHCGR | `lshr_human` | 699 |
| TSHR | `tshr_human` | 764 |

Los pares de FSHR y TSHR provienen de la auditoría de Fase 2. Para LHCGR se archivaron los modelos activo e inactivo de GPCRdb y se comprobó que ambos coinciden residuo por residuo con el FASTA vigente. Las fuentes de las seis coordenadas, método, fecha, cadena y hashes constan en `pilot_structures.csv`. Se regeneraron seis matrices de distancia Cα y seis índices. Cada índice sigue la numeración de la cadena A, la distancia se expresa en Å y los valores se limitan a 50 Å según el formato del benchmark. Las dos condiciones usan la misma topología DeepTMHMM histórica.

## Puntuación interna y evaluación externa

Se compiló una selección de 29 archivos fuente originales de Transept-core, verificados con los hashes de sus objetos Git, en el commit `50ce3074a76941154fd268ef1f875d2ad65f6ff5` de `develop-joel`. `Phase4Pilot.java` usa directamente `ThreeLineTopologyReader`, `StructureLoader` y `BaselineScorer`. Se ejecutó con Temurin JDK 25.0.5, compilando para Java 21. Las seis combinaciones receptor–estado obtuvieron `NUMBERED`, identidad 1,0 y cobertura 1,0. Las doce puntuaciones generadas son finitas.

El alineamiento de control se generó por estrella centrada en LHCGR. Los alineamientos globales por pares usan BLOSUM62 y una penalización lineal de −8. El control se preparó sin consultar las correspondencias de referencia. Se conservaron cinco proyecciones del alineamiento histórico de secuencia para comprobar carga y puntuación. Las proyecciones corresponden a ClustalW, Kalign, MAFFT, MUSCLE5 y T-Coffee de `classA_003`. Su composición original incluía otras secuencias. MUSCLE v5.3 para Windows falló al iniciarse por un error de reasignación de DLL. Por ello las proyecciones conservan su procedencia histórica y el único alineamiento generado en esta prueba es el control por estrella.

| Salida del alineamiento de control | Modelos activos | Modelos inactivos |
| --- | ---: | ---: |
| SOPwTP | 5496 | 5496 |
| lDDT | 0,854290 | 0,828081 |
| Precisión, recobrado y F1 de pares sobre GPCRdb TM1–TM7 | 1,000000 | 1,000000 |

`core_baselines.csv` contiene las puntuaciones nativas y distingue las condiciones estructurales. `external_numbered_tm_scores.csv` conserva una puntuación por alineamiento, común a ambas condiciones, porque compara las mismas secuencias, máscara y alineamientos. Un par predicho se cuenta solo si sus dos residuos pertenecen a posiciones numeradas TM1–TM7. Hay 653 posiciones numeradas y 649 pares de referencia; los seis alineamientos recuperaron los 649 pares. El empate delimita la capacidad de discriminación de este piloto. Con un desplazamiento deliberado de una columna en una secuencia, el F1 bajó a 0,335925. El cargador también rechazó un índice de residuo alterado.

Los valores corresponden a una prueba técnica. El método de predicción de FSHR y LHCGR difiere entre las dos condiciones y los valores de lDDT corresponden a las coordenadas de entrada de cada una. Quedan pendientes la selección de paneles por estado, los alineamientos de novo de los métodos planificados, el ejecutable completo de optimización y las corridas del estudio. `panel_regeneration_inventory.csv` identifica qué derivados requieren regeneración según los cambios de secuencia, topología o estructura. Las matrices, los alineamientos y las referencias históricas se verificaron contra el commit de partida.

Fuentes. [Transept-core, código fijado](https://github.com/jMetal/Transept-core/tree/50ce3074a76941154fd268ef1f875d2ad65f6ff5) · [GPCRdb, LHCGR activo](https://gpcrdb.org/structure/structure_models/receptor/lshr_human_active) · [GPCRdb, LHCGR inactivo](https://gpcrdb.org/structure/structure_models/receptor/lshr_human_inactive) · [MUSCLE v5.3](https://github.com/rcedgar/muscle/releases/tag/v5.3).

## Reproducción

Desde la raíz del dataset, indicar en `$core` la ruta del checkout de Transept-core fijado al commit de arriba. La lista de fuentes usadas está en `sources/core_source_manifest.csv`. El procedimiento construye únicamente las clases de carga y puntuación requeridas por el piloto.

```powershell
$core = 'C:\ruta\Transept-core'
$pilot = 'GPCRdb/audit/phase4'
$classes = Join-Path $env:TEMP 'gpcr-phase4-classes'
New-Item -ItemType Directory -Path $classes -Force | Out-Null
$files = (Import-Csv "$pilot/sources/core_source_manifest.csv").path | ForEach-Object { Join-Path $core $_ }
python -B -X utf8 scripts/prepare_phase4_pilot.py GPCRdb --output $pilot
javac --release 21 -encoding UTF-8 -d $classes $files scripts/Phase4Pilot.java
java -Xmx768m -cp $classes Phase4Pilot $pilot
python -B -X utf8 scripts/evaluate_phase4_tm.py $pilot
```

La segunda ejecución reprodujo 44 archivos byte por byte. `SHA256SUMS` registra hashes exactos de archivos binarios y hashes con LF normalizado para los archivos de texto.
