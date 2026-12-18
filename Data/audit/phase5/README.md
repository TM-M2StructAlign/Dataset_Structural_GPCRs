# Fase 5. RMSD y control de calidad

**18/12/2026 · R1-m8.** La observación del revisor pide aclarar el propósito de los archivos RMSD de `Tests/` y su relación con los estados de activación. El manuscrito original enumera los archivos de ejecución de los alineadores. Esta auditoría documenta qué contienen, qué cifras se pueden reproducir y qué comprobaciones se incorporan al benchmark.

## Resultados históricos

| Origen | Tablas y pares | Resultado de la reproducción |
| --- | ---: | --- |
| Caretta | 16 tablas, 6.811 pares | Los 6.811 pares coinciden a la precisión de cuatro decimales de los archivos, usando los PDB de los paneles históricos y las columnas compartidas de los FASTA archivados. |
| mTM-align 20180725 | 16 tablas, 6.707 pares | El RMSD medio del núcleo común de los 16 logs se reprodujo desde `cc.pdb`. La mayor diferencia fue 0,000041 Å, coherente con las coordenadas y cifras redondeadas del archivo. |

Las 32 matrices son cuadradas y simétricas, con diagonal cero y valores finitos no negativos. Cada método tiene nueve paneles históricos completos y siete subconjuntos retirados. El flujo de Caretta solicita la matriz con `--matrix`. El código upstream ajusta los pares de Cα de cada alineamiento en modo `superpose_first=False`. Se reprodujeron los números con los FASTA archivados y las coordenadas históricas mediante un ajuste rígido de mínimos cuadrados.

Las salidas de mTM-align distinguen el RMSD de núcleo común (`ccRMSD`), el RMSD global del log y la matriz `pairwise_rmsd.txt`. Se comprobó la primera pareja fuera de la diagonal de cada matriz con el MSA y el PDB finales. El valor difiere de la entrada archivada en 15 de 16 comprobaciones. En `classA_001`, 5HT1A–5HT1B presenta 2,669 Å en la matriz archivada y 1,454 Å con las correspondencias del MSA final. El inventario conserva los dos valores y la procedencia. El procedimiento original de la matriz pareada requeriría la reconstrucción del ejecutable y sus correspondencias de entrada. En los logs de `classB2` y `classB2_19`, el RMSD global figura como `-nan`; sus matrices pareadas contienen valores finitos.

Las salidas de `Tests/` se conservan como archivos históricos de ejecución. El RMSD se usa para describir correspondencias y cobertura estructural, y como diagnóstico complementario de sensibilidad conformacional. Los objetivos de Transept y sus resultados comparativos se reportan de acuerdo con su protocolo.

Fuentes. [Caretta](https://doi.org/10.1016/j.csbj.2020.03.011) · [Código de Caretta](https://github.com/TurtleTools/caretta/blob/master/caretta/multiple_alignment.py) · [mTM-align](https://doi.org/10.1093/bioinformatics/btx828) · [Documentación de mTM-align](https://yanglab.qd.sdu.edu.cn/mTM-align/news.html).

## Control actual con el núcleo numerado TM1–TM7

Se emparejaron los Cα por segmento, esquema y número genérico de GPCRdb, validando previamente la correspondencia con el FASTA. En cada comparación se centraron las coordenadas y se ajustó una rotación propia por Kabsch con pesos iguales, excluyendo reflexiones y manteniendo todos los pares con coordenadas. El RMSD es la raíz cuadrada de la media de las distancias euclidianas al cuadrado, expresada en Å. Se archivaron el número de puntos por estructura, la cobertura sobre cada máscara, el método, el estado de origen y los hashes. H8, bucles y terminales quedan fuera de esta métrica.

- **Mismo receptor, modelos predichos.** 31 pares activo–inactivo de las altas de Class A, con 224–249 Cα por comparación. RMSD mediano de 1,73 Å, con intervalo observado de 0,16 a 3,39 Å. Se conservan las etiquetas de origen y la revisión geométrica de Fase 2.
- **Receptores distintos del mismo panel.** 99 pares en cada una de las dos condiciones de origen de las altas. Se usó la intersección de sitios numerados para cada pareja. Las 198 comparaciones sirven para evaluar sensibilidad y cobertura.
- **MCHR1 experimental.** El ajuste de la cadena R entre 8WWK y 8YNS dio **2,41 Å** en **222 de 228** Cα numerados compartidos. Se aplicó el mapa de Fase 2 para excluir inserciones de los constructos. Se emplea como control de un cambio conformacional que involucra el mismo receptor.

Fuentes. [Kabsch, 1976](https://doi.org/10.1107/S0567739476001873) · [PDB 8WWK](https://www.rcsb.org/structure/8WWK) · [PDB 8YNS](https://www.rcsb.org/structure/8YNS).

## Estado técnico del benchmark

| Comprobación sobre la raíz GPCRdb | Receptores |
| --- | ---: |
| FASTA, manifest y topología con la misma secuencia y orden | 316 |
| PDB presente | 314 |
| Correspondencia Cα exacta de secuencia completa | 305 |
| Cobertura completa sobre la máscara TM de entrada | 312 |
| Matriz e índice presentes, con numeración coherente con el PDB | 309 |
| En revisión por cobertura, secuencia o isoforma | 9 |
| PDB ausente en la raíz principal | 2 |

`celr2_human` y `celr3_human` son los dos casos sin PDB instalado en la raíz principal. La Fase 2 conserva pares candidatos de ambos receptores. Los 11 casos se detallan en `structure_holds.csv`. También siguen pendientes las dos predicciones DeepTMHMM de Retinal, la revisión científica de las etiquetas conformacionales y los baselines del protocolo.

## Archivos y reproducción

- [historical_rmsd_inventory.csv](historical_rmsd_inventory.csv) registra las 32 tablas, sus hashes y las comprobaciones contra los artefactos originales.
- [same_receptor_rmsd.csv](same_receptor_rmsd.csv) contiene los 31 pares predichos y el control experimental.
- [within_state_rmsd.csv](within_state_rmsd.csv) contiene las comparaciones dentro de cada panel y condición.
- [benchmark_qc.csv](benchmark_qc.csv) y [structure_holds.csv](structure_holds.csv) registran el estado de los 15 paneles.

Desde la raíz del repositorio, ejecutar `python -B -X utf8 scripts/audit_rmsd_phase5.py GPCRdb --output GPCRdb/audit/phase5` con Python 3.12 y NumPy 2.3.5. El ajuste se comprueba con una rotación y traslación conocidas, una reflexión y la inversión del orden de las estructuras. Los archivos originales se leen directamente desde `Tests/` y las rutas principales del dataset.

