# Fase 6. Rutas y preparación de la versión candidata

**Fecha:** 18/12/2026  
**Manuscrito:** DIB-D-26-03030  
**Versión propuesta:** v2.0.0, candidata local para aprobación de los autores.  
**Versión archivada:** v1.0.0, commit `75287f1da907248aa29b8fb5adf17a4c63891797`. [DOI de v1.0.0](https://doi.org/10.5281/zenodo.23243974).

## Migración de rutas

| Uso | Ruta anterior | Ruta vigente |
| --- | --- | --- |
| Raíz del benchmark y `--data-root` de Transept | `GPCRdb/` | `Data/` |
| Referencias completas y numeradas de GPCRdb | `GPCRdb/reference_alignments/` | `Data/GPCRdb_reference_alignments/` |
| Condiciones estructurales pareadas | `GPCRdb/conditions/{active,inactive}/` | `Data/conditions/{active,inactive}/` |

Tras los dos movimientos, los 2.463 archivos coincidían byte a byte con el inventario previo. El paso siguiente actualizó rutas portables en el índice de 102 baselines y en las listas de mTM-align y MUSTANG. Las 18 listas históricas mantienen la composición anterior. Se añadieron dos listas por cada uno de los seis paneles nuevos con los modelos instalados. Los lanzadores traducen las listas a rutas absolutas de la copia donde se ejecutan. Los scripts compartidos toman `Data/` desde el checkout o un directorio indicado mediante `BENCHMARK_DATA_ROOT`. Las notas de auditoría anteriores pueden conservar las rutas que estaban vigentes en esas fases.

La integración conserva los FASTA y topologías completos de los 316 receptores, los 15 paneles y las 30 vistas de referencia numerada. Los archivos en `Tests/` y la etiqueta v1.0.0 se conservan como evidencia histórica. El campo `fasta` de `Data/precomputed/baselines.csv` es relativo a `Data/`; los mensajes originales de ejecución reflejan las rutas del entorno que los generó.

## Verificación reproducible

Desde la raíz del repositorio, ejecutar `python -B -X utf8 scripts/verify_release_candidate.py`. El verificador comprueba secuencias y topologías, referencias, listas de los alineadores, rutas de baselines y hashes de las entradas de Class A. [file_manifest.csv](file_manifest.csv) registra el SHA-256 de los archivos de `Data/`; excluye el propio manifiesto y normaliza CRLF a LF en archivos de texto identificados. Las coordenadas comprimidas y las demás fuentes binarias se verifican por bytes exactos.

- **Transept-core.** Se recompilaron las 29 fuentes fijadas en `50ce3074a76941154fd268ef1f875d2ad65f6ff5` y se repitió `Phase4ClassAControl --verify-installed Data`. Se verificaron 94 mapeos estructurales y 18 puntuaciones de control a través de la raíz principal y las dos condiciones pareadas. [Mapeos](../phase4/installed_class_a/core_mapping.csv) · [Puntuaciones](../phase4/installed_class_a/core_baselines.csv).
- **Auditorías.** Desde la nueva raíz se reprodujeron los 67 archivos de Fase 3 y los cinco CSV de Fase 5. Se verificó además que la instalación de las 32 altas es repetible.
- **Flujos Linux.** Se comprobaron las rutas y los archivos fuente de los lanzadores. La ejecución de Bash requiere un entorno Linux operativo; el Bash disponible en Windows no pudo iniciarse en la sesión. El ejecutor externo de Azure requiere sustituir la raíz y la ruta de referencia según la tabla y verificar el evaluador en la fase experimental.

## Alcance de publicación

Las coordenadas, topologías, matrices y referencias conservan la procedencia de los inventarios técnicos. La documentación oficial de GPCRdb indica CC BY 4.0 para sus datos. AlphaFold DB indica CC BY 4.0 para sus datos generales y condiciones distintas para su colección Kinome. Los archivos del PDB archive se ofrecen bajo CC0. La versión candidata debe conservar las atribuciones y términos correspondientes a los materiales efectivamente distribuidos. [GPCRdb](https://docs.gpcrdb.org/legal_notice.html) · [AlphaFold DB](https://www.alphafold.ebi.ac.uk/download) · [wwPDB](https://www.wwpdb.org/about/usage-policies).

La decisión editorial sobre los 11 casos estructurales, las dos topologías DeepTMHMM de Retinal, la validación científica de estados y la aprobación del alcance preceden a una release congelada. También siguen pendientes las referencias completas de las seis altas y los baselines del protocolo. El identificador de versión y el DOI se asignarán a la publicación aprobada; el DOI de v1.0.0 identifica el archivo histórico.

