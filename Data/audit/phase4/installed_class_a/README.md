# Verificación de las entradas integradas de Class A

**18/12/2026.** Se instalaron las altas de Class A en el árbol principal de `GPCRdb` a partir de la selección estructural y los derivados auditados. Los seis paneles se pueden cargar desde las rutas estándar de Transept-core.

| Raíz para Transept | Paneles | Receptores | PDB y matrices Cα | Retinal |
| --- | ---: | ---: | ---: | ---: |
| `GPCRdb` | 6 | 32 | 32 | 7 |
| `GPCRdb/conditions/active` | 6 | 31 | 31 | 6 |
| `GPCRdb/conditions/inactive` | 6 | 31 | 31 | 6 |

La raíz principal usa los modelos etiquetados como inactivos de GPCRdb para los 31 receptores pareados y el modelo de AlphaFold DB de OPSR, cuyo estado permanece indeterminado. Los dos conjuntos pareados contienen las mismas secuencias, topologías y controles de alineamiento. Cada conjunto emplea las coordenadas correspondientes a su etiqueta de estado. La validación científica de los seis pares marcados por el diagnóstico geométrico sigue abierta.

Las topologías de 30 receptores de las altas provienen de DeepTMHMM con identidad de secuencia completa. La máscara de OPSB y OPSR usa los siete límites curados de GPCRdb. Codifica con `M` los intervalos TM1–TM7 y con `U` los residuos restantes. GPCRdb aportó los límites para esas dos entradas y la predicción DeepTMHMM sigue pendiente. La máscara de evaluación numerada es un artefacto separado del archivo de topología de entrada. Los 15 paneles tienen ambas vistas de referencia numerada en `reference_alignments/tm1_tm7/` y `reference_alignments/tm1_tm7_h8/`.

- [Inventario estructural, rutas y hashes](../../../structural_inputs.csv)
- [Procedencia de topología](../../../sequences/tmregions/topology_sources.csv)
- [Mapeos comprobados por Transept-core](core_mapping.csv)
- [Puntuaciones de los controles en las rutas de uso](core_baselines.csv)

Se compilaron las 29 fuentes originales de Transept-core del commit `50ce3074a76941154fd268ef1f875d2ad65f6ff5` con los hashes de `../sources/core_source_manifest.csv`. Transept-core verificó las 94 cargas y obtuvo `NUMBERED`, identidad 1,0 y cobertura 1,0 en todas ellas. Se obtuvieron puntuaciones finitas SOPwTP y lDDT para los controles de los 18 pares panel-raíz. El alineamiento por estrella sirve para comprobar las entradas. Los alineamientos del protocolo experimental siguen pendientes.

Desde la raíz del repositorio, `python -B scripts/install_class_a_inputs.py GPCRdb` instala los datos desde las auditorías y se puede repetir para verificar que los archivos instalados coinciden. Tras compilar las fuentes de Transept-core y `scripts/Phase4Pilot.java` y `scripts/Phase4ClassAControl.java` para Java 21, ejecutar `java -Xmx768m -cp <clases> Phase4ClassAControl --verify-installed GPCRdb` para reproducir los informes de Transept-core.

