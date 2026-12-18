# Fase 3 · Referencias numeradas y topología GPCR

**Estado al 18/12/2026.** Referencias numeradas preparadas para los 15 paneles y 316 receptores. Los 12 archivos XLSX se descargaron de la tabla oficial de GPCRdb. `sources/source_snapshots.csv` registra la hora UTC de cada descarga, el SHA-256, el esquema usado y la URL. La interfaz de exportación carece de un identificador de release visible.

| Resultado | Recuento |
| --- | ---: |
| Receptores con posiciones GPCRdb numeradas verificadas contra FASTA | 316 |
| Correspondencias exactas de residuo y número genérico | 72.879 |
| Posiciones numeradas en TM1–TM7 | 68.462 |
| Posiciones numeradas en H8 | 4.417 |
| Receptores con H8 numerada | 307 |
| Referencias FASTA por panel, en dos vistas | 30 |
| Receptores con topología DeepTMHMM verificable | 314 |

## Referencias y máscaras

`tm1_tm7/` y `tm1_tm7_h8/` contienen una referencia FASTA por panel y su mapa de columnas. Cada columna representa un número genérico de GPCRdb dentro del segmento correspondiente. Se conservaron el orden de receptores del manifiesto y solamente las columnas con algún residuo verificado. Los huecos del FASTA representan ausencia de una correspondencia numerada en ese receptor. H8 se añadió donde GPCRdb la anotó. Los extremos, bucles y segmentos extracelulares GAIN quedaron fuera de las vistas destinadas a puntuación.

Se usaron los esquemas de GPCRdb nativos de las clases A, B, C y F. En gusto tipo 2 se conservó la numeración GPCRdb(A) que devolvió la exportación para estos miembros, aplicada dentro del panel T2. El archivo `numbered_residue_map.csv` enlaza posición GPCRdb, posición FASTA, aminoácido, segmento, número genérico, fila y columna del archivo fuente. El término «verificado» en este mapa se refiere a la concordancia de los aminoácidos numerados.

Se cotejaron 284 secuencias de las nueve referencias históricas. Para 283, la secuencia sin huecos coincide con el FASTA vigente. El alineamiento histórico de `agrv1_human` contiene 5.061 aminoácidos frente a 6.306 en el FASTA del benchmark, por lo que su columna histórica quedó sin mapear. La exportación actual proporcionó 159 posiciones TM y 13 de H8 verificadas de `agrv1_human`. En `mchr1_human` se aplicó el desplazamiento de 69 residuos comprobado en Fase 2 entre las secuencias de 353 y 422 aminoácidos. La máscara conserva las coordenadas del FASTA del benchmark.

Las referencias completas históricas permanecen en `GPCRdb/reference_alignments/`. Los seis paneles añadidos ya tienen sus vistas numeradas. La adquisición de referencias completas contemporáneas y la validación de correspondencias en regiones sin numerar siguen pendientes. Las vistas numeradas están listas para revisión; las corridas comparativas dependen de aprobar los paneles estructurales.

## Comparación de topologías

Se verificaron 284 anotaciones DeepTMHMM históricas y se recuperaron 30 adicionales del archivo `gross_817_uniprot.3line` por coincidencia de la secuencia completa. `sources/supplemental_topology_sources.csv` registra las cabeceras originales y el hash de su archivo fuente. `opsb_human` y `opsr_human` tienen límites GPCRdb comprobados y quedan pendientes de una predicción DeepTMHMM.

El 71,2 % de los residuos TM numerados de GPCRdb en los 314 receptores comparables aparece como membrana (`M`) en DeepTMHMM, usando la suma de residuos como denominador. La mediana por receptor fue 69,7 %. Esa fracción compara el núcleo numerado y no estima concordancia de todos los límites. Los límites TM completos recuperados del servicio de residuos cubren 17 controles, de los cuales 15 tienen ambas anotaciones. El índice de Jaccard de las dos máscaras TM completas tuvo una mediana de 0,716 en esos 15 controles. H8 quedó fuera de la comparación de membrana.

DeepTMHMM aporta la máscara predictiva usada por los métodos que requieren una topología de entrada generalizable. Las correspondencias GPCRdb numeradas son la referencia de evaluación externa de alineamientos. Los límites de GPCRdb y DeepTMHMM quedan disponibles para análisis de sensibilidad. El alcance de un GPCRdb TM completo y el de una región predicha en membrana deben documentarse por separado al interpretar sus intersecciones.

Fuentes. [Tabla de numeración GPCRdb](https://gpcrdb.org/residue/residuetable) · [Servicios de GPCRdb](https://docs.gpcrdb.org/web_services.html).

## Reproducción

Desde la raíz del repositorio, ejecutar `python -B -X utf8 scripts/audit_references_phase3.py GPCRdb --output GPCRdb/audit/phase3`. El script verifica los hashes de exportación, confronta las letras numeradas con el FASTA y genera los mapas, las dos vistas y los informes de topología. El inventario de archivos se encuentra en `SHA256SUMS`.
