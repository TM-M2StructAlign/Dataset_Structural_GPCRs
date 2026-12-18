# Fase 4. Derivados para las 32 altas de Class A

Entrada del dataset en el commit **6718109**. Ejecución local del 18 de diciembre de 2026. Los directorios `active`, `inactive` y `unassigned` contienen FASTA, PDB de cadena A, matrices Cα e índices por condición. Las distancias están en Å, redondeadas a cuatro decimales y limitadas a 50 Å, con índices de residuo 1 a N en el orden del FASTA. Se conservaron los hashes en [derived_matrices.csv](derived_matrices.csv). La selección y las fuentes están en [el registro estructural de Fase 2](../../phase2/class_a_selection/README.md).

| Panel | FASTA completo | Pares de modelos | Control de estado indeterminado | DeepTMHMM del conjunto pareado |
| --- | ---: | ---: | ---: | ---: |
| Alicarboxylic acid | 5 | 5 | 0 | 5/5 |
| Melatonin | 2 | 2 | 0 | 2/2 |
| Nucleotide | 12 | 12 | 0 | 12/12 |
| Proton | 4 | 4 | 0 | 4/4 |
| Retinal | 7 | 6 | 1 | 5/6 |
| Steroid | 2 | 2 | 0 | 2/2 |
| **Total** | **32** | **31** | **1** | **30/31** |

La topología por estado se preparó con las anotaciones DeepTMHMM de Fase 3 para los cinco paneles completos. Los estados activo e inactivo emplean la misma composición, secuencia y topología. `opsb_human` requiere anotación para habilitar Retinal pareado. `opsr_human` requiere anotación para el panel completo y un par de modelos con identidad exacta antes de incluirlo en una comparación de estados. Ambos conservan límites TM1–TM7 de GPCRdb auditados en Fase 3.

## Alineamientos y validación

Se generaron siete controles de novo por alineamiento global en estrella con BLOSUM62, penalización lineal de −8 y el primer receptor del FASTA como centro. Se preparó un control por panel completo y un control adicional para los seis receptores del Retinal pareado. Los archivos de cada comparación de estados son byte a byte idénticos entre condiciones. [alignment_provenance.csv](alignment_provenance.csv) registra el centro y el alcance. [external_numbered_tm_scores.csv](external_numbered_tm_scores.csv) registra la comprobación externa con Pair F1 sobre numeración GPCRdb TM1–TM7. Un par predicho se contabiliza si ambos residuos tienen numeración dentro de la máscara.

Las 63 matrices y sus índices se cotejaron con los PDB y los FASTA. Se recalcularon independientemente 8.223.596 valores de distancia. Se compiló el lector y evaluador original de Transept-core desde 29 archivos verificados por hash del commit `50ce3074a76941154fd268ef1f875d2ad65f6ff5`. En los cinco paneles con DeepTMHMM completo, el lector verificó 50 combinaciones receptor-estado con estado `NUMBERED`, identidad 1,0 y cobertura 1,0. Se obtuvieron diez pares finitos de SOPwTP y lDDT para el control secuencial. Los registros están en [core_mapping.csv](core_mapping.csv) y [core_baselines.csv](core_baselines.csv).

Los controles por estrella sirven para validar entradas y puntuación. Quedan pendientes los baselines secuenciales y estructurales del protocolo, el procesamiento de Retinal tras completar DeepTMHMM, y la aceptación científica de los estados. El ZIP de coordenadas carece de PAE. La campaña de optimización y el resto del benchmark quedan registrados en el inventario de la Fase 4.

## Reproducción

Desde la raíz del dataset, indicar en `$transeptCore` la ruta a un checkout en el commit descrito. Se usa Python 3.10+ y un JDK 21+. La lista de fuentes originales de Java está en `GPCRdb/audit/phase4/sources/core_source_manifest.csv`.

```powershell
$transeptCore = 'C:\ruta\Transept-core'
$classASelection = 'GPCRdb/audit/phase2/class_a_selection'
$classADerivatives = 'GPCRdb/audit/phase4/class_a_new'
$classAClasses = Join-Path $env:TEMP 'gpcr-class-a-classes'
$classAArchive = Join-Path $classASelection 'sources/GPCRdb_models.zip'
$classARetrieved = (Import-Csv "$classASelection/source_snapshots.csv").retrieved_utc
$classACoreSources = (Import-Csv 'GPCRdb/audit/phase4/sources/core_source_manifest.csv').path |
  ForEach-Object { Join-Path $transeptCore $_ }

python -B scripts/prepare_phase4_class_a_new.py GPCRdb --archive $classAArchive --selection $classASelection --output $classADerivatives --retrieved-utc $classARetrieved
New-Item -ItemType Directory -Path $classAClasses -Force | Out-Null
javac --release 21 -encoding UTF-8 -d $classAClasses $classACoreSources scripts/Phase4Pilot.java scripts/Phase4ClassAControl.java
java -Xmx768m -cp $classAClasses Phase4ClassAControl $classADerivatives
python -B scripts/verify_phase4_class_a_new.py GPCRdb $classADerivatives
```

