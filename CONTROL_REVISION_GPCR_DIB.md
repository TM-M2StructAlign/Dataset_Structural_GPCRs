# Proyecto: GPCR Structural Benchmark — Data in Brief Revision

**Fecha inicial de seguimiento:** 18/12/2026  
**Manuscrito:** DIB-D-26-03030 — *A Curated Dataset of Human GPCR Sequences, AlphaFold-Predicted Structures, Transmembrane Topologies, and Reference Alignments for Structural Bioinformatics*  
**Estado:** Major revision — Reviewer 1. Prórroga de una semana aceptada por la editora; verificar fecha exacta de entrega en el portal.  
**Investigadores:** Joel Cedeño-Muñoz, Cristian Zambrano-Vega, Antonio J. Nebro.  
**Skill asociada:** revise-gpcr-data-in-brief.

## Alcance del nuevo proyecto
Revisar el artículo de datos y publicar, tras validación y autorización, una nueva versión reproducible del benchmark humano de GPCRs. Esta versión será el insumo congelado del nuevo trabajo experimental de Transept. Mantener separados el artículo Data in Brief, el artículo experimental y la App Note de Bioinformatics.

## Instrucciones para ChatGPT
Actúa como especialista en bioinformática estructural, GPCRdb, alineamiento de proteínas transmembrana y evaluación reproducible de métodos multiobjetivo. Usa la skill @revise-gpcr-data-in-brief y la guía oficial de Data in Brief. Lee el manuscrito, los comentarios originales, los archivos vigentes y esta matriz antes de trabajar. No inventes datos, resultados, estructuras ni referencias. Identifica cada corrección, la evidencia que la cierra y el efecto que tiene sobre los alineamientos, el código y el manuscrito. Redacta respuestas en inglés científico cuando se solicite. Mantén esta matriz actualizada con acciones completadas y pendientes. No hagas push, publiques datos, envíes artículos ni lances experimentos Azure sin autorización explícita.

## Matriz inicial
Los estados representan trabajo todavía no verificado en esta revisión; no afirmaciones sobre qué correcciones ya realizaron los autores.

| ID | Acción | Evidencia de cierre | Estado |
|---|---|---|---|
| R1-M1 | Ampliar familias Class A; justificar exclusiones incluidas orphan y odorantes | Manifest, clasificación y tabla de tamaños nuevos | En curso |
| R1-M2 | Eliminar subconjuntos de 19 de la versión activa, usar paneles completos | GPCRdb/audit/phase1/retired_paths.csv, baselines e inventario activo | Verificado en datos locales. Pendiente actualización editorial. |
| R1-M3 | GPCRdb completo más referencia numerada/máscara TM1–TM7 y H8 cuando aplique | FASTA, mapa residuo-número, tests de máscara | Referencias numeradas verificadas en los 15 paneles. Pendientes referencias completas de las altas. |
| R1-M4 | Auditar estados de activación y decidir paneles estructurales compatibles | Tabla por receptor/modelo, evidencia, limitaciones y política de selección | En curso. Diez pares predichos exactos y un par experimental TM de MCHR1 verificados como candidatos. |
| R1-M5 | Renombrar raíz a Data y carpeta GPCRdb_reference_alignments | Árbol actualizado y tests de rutas | Pendiente |
| R1-m1 | Registrar fecha/versión GPCRdb | Manifest con fecha, versión, consulta y hash | Fecha UTC y hashes de la nueva extracción verificados. Release no visible en la exportación. |
| R1-m2 | Contrastar DeepTMHMM y topología GPCRdb; justificar selección | Tabla de concordancia, mapeo y método | Comparación del núcleo TM para 314 receptores. Límites completos cotejados en 15 controles. |
| R1-m3 | Corregir cm12_human por cml2_human | Búsqueda y validación de ID | Identificador verificado en los datos. Pendiente corrección editorial. |
| R1-m4 | Verificar npy6r_human/Q99463 y sustituciones estructurales | Registro AFDB/RCSB, mapa, texto corregido | Modelo local Q99463 verificado. Pendiente corrección editorial y decisión estructural. |
| R1-m5 | Criterio estructural sin preferencia X-ray injustificada | Ranking reproducible, cobertura/calidad/estado | En curso. Política de selección documentada. |
| R1-m6 | Identificar cadena receptora | Mapa secuencia-cadena, cobertura y motivo | En curso. Cadenas y cobertura auditadas en el inventario local. |
| R1-m7 | Estandarizar FASTA | Validación de IDs, secuencia sin gaps y longitud alineada | Pendiente |
| R1-m8 | Aclarar propósito y método RMSD | Script, parámetros, cobertura, estados y descripción | Pendiente |

## Fases y puerta de salida
1. Inventario completo y alcance (M1, M2).
2. Auditoría y reconstrucción estructural (M4, m3–m6).
3. Referencias, numeración genérica y topología (M3, m1, m2).
4. Regenerar únicamente alineamientos y derivados afectados; validar todos (m7).
5. RMSD y control de calidad (m8).
6. Rutas y releases; presentar versión propuesta v2.0.0 si autores aprueban (M5).
7. Manuscrito, carta de respuesta a cada comentario, repositorio citable, acceso, declaraciones y paquete de revisión.
8. Solo con versión congelada: campaña de Transept.

## Transept: protocolo acordado y aspectos por confirmar
- Full datasets, número de problemas por confirmar después de ampliar la Class A; sin *_19.
- Evaluar todos los baselines precomputed con SOPwTP y lDDT del Transept-core actual; comprobar signo, sentido y escala. Regenerar solo cuando cambie alguna entrada relevante. Validar duplicados como usalign_clean.
- NSGA-II, 25 000 evaluaciones, 10 ejecuciones independientes por dataset; RNG: 0, 21, 42, 63, 84, 105, 126, 147, 168, 189. Verificar versión, parámetros, configuración y CLI con develop-joel o release consolidada.
- Conservar todos los frentes y seleccionar SOPwTP, lDDT y Balanced con criterio predefinido para cada corrida; medianas, IQR, HV, IGD+, análisis estadístico por dataset.
- Evaluación externa: Pair F1 en posiciones numeradas, TM-pair F1, TM-gap, conservación de hélices/motivos según clase, cobertura, contactos y superposición Cα en estructuras de estado comparable; sin BAliScore SP/TC. No confundir mejora de objetivos optimizados con confirmación biológica independiente.
- Comparar coste adicional de optimización (tiempo y memoria), reportar generación de seeds por separado.
- No iniciar campaña definitiva hasta que los datos, topología, referencias, estructuras, alineamientos y scripts estén verificados y versionados.

## Organización de archivos (estructura lógica)
- 01_Manuscrito: manuscrito enviado, editable, versiones revisadas, plantilla oficial.
- 02_Revision: comentarios originales, carta editorial, respuestas y este control.
- 03_Benchmark: manifests, README, rutas, changelog, scripts y URL de versión del dataset.
- 04_Control_calidad: cobertura, estados, mapeos, referencias y topología, validaciones de FASTA y RMSD.
- 05_Transept: memoria, protocolo Azure, scripts y reportes experimentales.
- 06_Referencias: papers y guías pertinentes.
- 07_Entrega: artículo revisado y respuesta punto a punto, tablas y evidencia, enlace/DOI verificado.
En el proyecto ChatGPT se pueden usar prefijos de archivo o vincular una carpeta compatible. No subir los datos masivos: usar repositorio/DOI y manifests.

## Enlaces
- https://github.com/JOELITO07/Dataset_Structural_GPCRs
- https://github.com/JOELITO07/TM-M2StructAlign-Paper
- https://github.com/jMetal/Transept-core
- https://github.com/jMetal/Transept
- https://www.sciencedirect.com/journal/data-in-brief/publish/guide-for-authors
- https://gpcrdb.org/
- https://alphafold.ebi.ac.uk/
- https://www.rcsb.org/

## Registro de seguimiento
| Fecha | ID | Decisión / acción | Evidencia | Responsable | Siguiente paso |
|---|---|---|---|---|---|
| 18/12/2026 | M1–M5, m1–m8 | Plan inicial de revisión; eliminación de *_19 acordada, resto requiere verificación | Comentarios aportados; artículo anterior y guía de DIB consultados | Por asignar | Obtener manuscrito editable y manifest actual; inventariar familias Class A |
| 18/12/2026 | R1-M1, M2 | En curso. Comprobados nueve FASTA y selección reducida. Sin cambios públicos | DIB-D-26-03030.pdf tabla 1, líneas 78–84, 163–173 y 224–226. Revisión pp. 1–2. Ver auditoría abajo | Por asignar | Congelar jerarquía humana y calcular diferencias por ID |

## Fase 1 — auditoría del 18/12/2026

El artículo identifica v1.0.0, DOI 10.5281/zenodo.23243974 y commit 75287f1da907248aa29b8fb5adf17a4c63891797. Consulta independiente de la rama predeterminada de https://github.com/TM-M2StructAlign/Dataset_Structural_GPCRs sin verificar igualdad binaria con Zenodo. Contando cabeceras FASTA por primer campo en GPCRdb/sequences/fasta/class*.fasta para los nueve nombres completos del CSV dataset_summary.csv se obtuvieron 284 IDs distintos. A_001–004 con 36, 76, 30 y 36. B1 15, B2 33, C 22, F 11 y T2 25. List19Proteins.txt confirma 12 serotonérgicos, 5 muscarínicos, 1 dopaminérgico y 1 adrenérgico. Retirar siete paneles de la versión activa. README atribuye el límite a mTM-align. Verificar cada ejecutable.

### Inventario candidato por subfamilia, pendiente de reconciliación con la API
Fuentes https://gpcrdb.org/protein/ , https://gpcrdb.org/ligand/ , https://gpcrdb.org/structure/homology_models/ y https://gpcrdb.org/protein/vn1r1_human/ . Las tablas de ligandos y modelos no son censos.

- Aminergic — 5-Hydroxytryptamine, Acetylcholine (muscarinic), Dopamine, Adrenoceptors, Histamine, Trace amine
- Peptide — Angiotensin, Apelin, Bombesin, Bradykinin, Cholecystokinin, Complement peptide, Endothelin, Formylpeptide, Galanin, Ghrelin, Gonadotrophin-releasing hormone, Kisspeptin, Melanin-concentrating hormone, Melanocortin, Motilin, Neuromedin U, Neuropeptide FF/neuropeptide AF, Neuropeptide S, Neuropeptide W/neuropeptide B, Neuropeptide Y, Neurotensin, Opioid, Orexin, QRFP, Prolactin-releasing peptide, Proteinase-activated, Relaxin family peptide, Somatostatin, Tachykinin, Thyrotropin-releasing hormone, Urotensin, Vasopressin and oxytocin
- Protein — Chemerin receptor, Chemokine, Glycoprotein hormone, Prokineticin
- Lipid — Lysophospholipid (LPA), Free fatty acid, Leukotriene, Lysophospholipid (S1P), Cannabinoid, GPR18, GPR55 and GPR119, Platelet-activating factor, Prostanoid
- Añadir Melatonin (melatonina), Nucleotide (adenosina y P2Y), Steroid (ácidos biliares y estrógeno acoplado a G), Alicarboxylic acid (hidroxicarboxilatos, oxoglutarato y succinato), Retinal (opsinas), Proton (sensibles a protones) y Orphan A (conservar divisiones de origen).
- B1 — calcitonina, CRF, glucagón, PTH, VIP/PACAP. B2 — ADGRA, B, C, D, E, F, G, L.
- C — sensor de calcio, GABA-B, glutamato y glicina metabotrópicos, gusto tipo 1, huérfanos. F — Frizzled/WNT y Smoothened. T2 — gusto tipo 2.
- Extensión humana propuesta O1 (OR51, 52, 56), O2 (OR1–14), V1 (VN1R). Revisar Unclassified, incluido GPR143, por separado. Excluir D1 fúngica por especie.

### Evidencia y pendientes
scripts/downloadsequences.py limita A a 001_001–004 y escribe nombres de slug distintos de los FASTA publicados. Recorrer jerarquía y mapear nombres, guardar respuesta, fecha UTC, versión y hash. Producir manifest por receptor con alta/baja/reclasificación, procedencia, secuencia y elegibilidad separada para estructura y referencia. Verificar cada exclusión y evitar MSA de un solo miembro. No se localizó manifest.csv en la raíz. No asumir ausencia de otros manifiestos.
R1-m3 en curso. classA_003.fasta contiene cml2_human y la línea 164 dice cm12_human. classA_002.fasta contiene npy6r_human. Pendiente verificar modelos y sustituciones. scripts/distanceandindex.py prioriza cadena A. B2 alcanza 6306 aa. Auditar estado, cobertura, cadena y mapa antes de regenerar derivados. Sin respuesta editorial nueva ni resultados experimentales. Ningún punto cerrado.


### Fase 1 — segundo control del 18/12/2026 · R1-M1 y R1-M2 en curso

Responsable del análisis: ChatGPT. Validación científica pendiente de los autores. Respuestas inglesas pendientes. Evidencia en Fase1_GPCR_DIB.zip, README.md, audit.py, historical.csv, representation.csv, manifest.csv y SHA256SUMS. Comentarios íntegros en DIB-D-26-03030-reviews.pdf, p. 1, Major issues 1 y 2.

- Verificado contra el commit 75287f1da907248aa29b8fb5adf17a4c63891797 de TM-M2StructAlign/Dataset_Structural_GPCRs. Nueve paneles completos, 284 IDs, tamaños y extremos de longitud concordantes con dataset_summary.csv. Siete reducidos y 133 secuencias idénticas a sus parentales. Coinciden en orden con List19Proteins.txt y downloadmsareferences_19.py. Cinco son prefijos de 19. A_003 cambia cml2 por xcr1 y B2 cambia celr1–3 por agrf3–5. generar_19version.py filtra por PDB local y orden, configurado para T2. Causa histórica individual sin verificar.
- GPCRdb, tabla de modelos en https://gpcrdb.org/structure/homology_models/ y fichas individuales del 18/12/2026. 802 IDs humanos de modelos y 279 coincidencias literales históricas. Piloto privado de 15 FASTA sin paneles reducidos, 316 IDs y hashes de secuencia únicos. Se conservan 284 históricos y se añaden como candidatos Melatonin 2, Nucleotide 12, Steroid 2, Alicarboxylic acid 5, Retinal 7 y Proton 4. Class A provisional 210. Separar paneles de dos para análisis por pares. Revisar 76 Orphan A, 57 O1, 350 O2 y 5 sin clasificar, además de V1 por otra fuente. La tabla no sustituye al censo humano.
- CRFR1/2 coinciden en secuencia con CRHR1/2. Confirmar accesiones y relación GP158/MGLYR. MCHR1 de la ficha coincide con residuos 70–422 históricos. Revisar isoforma antes de modificar. Lectura incompleta de AGRV1 descartada. Conservar original. Estados de GPCRdb no transferibles a AFDB.
- Siguiente control: obtener exportación íntegra y versionada de la jerarquía y proteínas humanas GPCRdb con fecha UTC y hashes. La consulta API no devolvió datos utilizables. Resolver excepciones, inclusión de huérfanos y alcance. Auditar scripts, tests, derivados y texto para retirar dependencias de reducidos en la distribución futura. No se modificó GitHub ni Zenodo. Sin campaña experimental ni cierre editorial.


### Fase 1 · Ejecución sobre el checkout local del 18/12/2026

**Responsable de ejecución:** ChatGPT. La validación científica y la congelación quedan pendientes.

- R1-M1 y R1-M2. Se reprodujo `Fase1_GPCR_DIB/audit.py` con Python 3.13 y `-X utf8` contra `C:\GDrive2026\TM-MSA\Datasets`. Las entradas usadas por el script coinciden con el commit histórico `75287f1da907248aa29b8fb5adf17a4c63891797`. Se verificaron los 22 checksums del paquete. Para los 15 FASTA se normalizaron los finales de línea CRLF a LF de la ejecución Windows.
- R1-M1. Copia candidata en `03_Benchmark/GPCRdb_Fase1`. El manifest contiene 316 identificadores y secuencias distintas, con orden, longitud y SHA-256. Se comprobaron 284 secuencias históricas y 32 candidatas de Melatonin (2), Nucleotide (12), Steroid (2), Alicarboxylic acid (5), Retinal (7) y Proton (4). Los 76 candidatos huérfanos de Class A quedan pendientes de revisión individual. La reconciliación con la API y las decisiones sobre secuencias e isoformas siguen pendientes.
- R1-M2. El piloto tiene 15 paneles completos y cero paneles reducidos. Se verificaron los siete subconjuntos originales y sus 133 registros. El inventario `audit/reduced_artifacts_pending.csv` identifica 78 rutas históricas de la carpeta de destino, incluida `List19Proteins.txt`. `precomputed/baselines.csv` contiene 78 filas asociadas a los reducidos. Persiste trabajo en scripts y reportes históricos; la distribución activa todavía requiere la revisión de esas dependencias.
- Bloqueo de instalación. `C:\GDrive2026\TM-MSA\Datasets\GPCRdb` está fuera de las rutas de escritura de esta sesión. La integración directa y el retiro de artefactos en esa carpeta quedan pendientes. Las anotaciones estructurales, la topología y los alineamientos de referencia de los paneles nuevos siguen pendientes para su uso experimental.

| Fecha | ID | Estado | Evidencia | Siguiente paso |
|---|---|---|---|---|
| 18/12/2026 | R1-M1 | En curso | `03_Benchmark/GPCRdb_Fase1/sequences/manifest.csv`, `panel_inventory.csv` y `SHA256SUMS` | Integración local, reconciliación GPCRdb y decisión de alcance |
| 18/12/2026 | R1-M2 | En curso | `audit/historical.csv`, `audit/representation.csv` y `audit/reduced_artifacts_pending.csv` | Habilitar escritura e integrar el piloto, preservando el acceso a v1.0.0 |

### Verificación del acceso de escritura

El usuario indicó que habilitó `C:\GDrive2026\TM-MSA\Datasets` como espacio de trabajo con permiso de escritura. La sesión sigue ejecutándose desde `C:\GDrive2026\TM-MSA\GPCR_DataInBrief` y el intento de crear un archivo temporal en `GPCRdb` devolvió «Access is denied». El piloto de 316 secuencias continúa preparado y pendiente de instalación desde una sesión con acceso efectivo al destino. El checkout del dataset sigue limpio.

### Fase 1 aplicada en el repositorio local · 18/12/2026

**Responsable de ejecución:** ChatGPT. **Destino:** `C:\GDrive2026\TM-MSA\Datasets`. **HEAD de partida:** `fbd040a48bcf1601757857f84e51250310b6e9c3`.

- **R1-M1, en curso.** Se instaló el piloto de secuencias con 316 receptores únicos en 15 paneles, de los cuales 210 pertenecen a Class A. Las 284 secuencias históricas conservaron su panel, orden, identificador y aminoácidos. Se añadieron 32 candidatos en Melatonin (2), Nucleotide (12), Steroid (2), Alicarboxylic acid (5), Retinal (7) y Proton (4). Se verificaron el manifest y el inventario de paneles contra los FASTA instalados. Los paneles de dos secuencias siguen destinados al análisis por pares.
- **R1-M2, verificado en datos activos locales.** Se retiraron los siete paneles reducidos de `GPCRdb/`, incluidas sus 85 rutas de datos y siete listas de entrada mTM-align halladas durante la instalación. El inventario registra 805 archivos de datos retirados y dos scripts históricos. El índice de baselines conserva 102 filas de paneles completos y se retiraron 78 filas reducidas. Se eliminaron las selecciones reducidas de los ejecutores afectados y se añadió el filtrado de corridas reducidas en el análisis y las métricas que exploran resultados previos. `Tests/` conserva resultados históricos. La etiqueta local `v1.0.0` sigue apuntando al commit `75287f1da907248aa29b8fb5adf17a4c63891797` con los siete paneles y sus 133 registros.
- **Evidencia.** `GPCRdb/sequences/manifest.csv`, `GPCRdb/sequences/panel_inventory.csv` y `GPCRdb/audit/phase1/`. Se verificaron 22 hashes del ZIP, 18 hashes de resultados regenerados, 27 hashes canónicos de los archivos de la instalación, el resultado de descubrimiento del análisis Pareto, el alcance del retiro y `git diff --check`. El chequeo con Bash quedó pendiente porque Git Bash y WSL devolvieron acceso denegado en este entorno Windows.
- **Pendientes.** Reconciliar el piloto con una extracción versionada de GPCRdb, resolver identificadores e isoformas y justificar el alcance de Orphan A, O1, O2, V1 y las entradas sin clasificar. Validar estados, cobertura estructural, anotaciones transmembranales y referencias. Actualizar el manuscrito y la respuesta editorial con evidencia. La instalación se realizó en la copia local.

### Fase 2 · Auditoría estructural local · 18/12/2026

**Responsable de ejecución:** ChatGPT. **Entrada:** commit `27c15ba` de la Fase 1. **Evidencia:** `GPCRdb/audit/phase2/` y `scripts/audit_structures_phase2.py`.

- Se auditaron los 316 receptores. Hay 282 PDB existentes, 31 modelos recuperados del archivo local `AlphaFolds2` y preparados en `candidate_models/`, y tres receptores sin coordenadas locales (`aa3r_human`, `celr2_human`, `celr3_human`). Se verificaron 304 coincidencias de secuencia con cobertura Cα completa y 155.394 correspondencias exactas individuales. Nueve casos con PDB quedan en revisión por secuencia, isoforma o cobertura.
- **R1-M4, en curso.** 7WUJ cadena E es el fragmento activo experimental de `agrg4_human`, con cobertura parcial de la proteína. El piloto de `adrb2_human` favorece la referencia inactiva 2RH1 (RMSE 0,438 Å frente a 6,917 Å para 3SN6 activa). El estado de 312 modelos presentes sigue indeterminado. La tabla de GPCRdb de Fase 1 lista ambos estados para 311 identificadores candidatos y falta comprobar sus coordenadas.
- **R1-m3 y R1-m4, en curso editorial.** `cml2_human` (P46091) coincide en FASTA, PDB y ficha GPCRdb. `npy6r_human` (Q99463) tiene un modelo AlphaFold local con 290/290 Cα en cadena A y coincide con GPCRdb. La ficha GPCRdb consultada registra cero estructuras experimentales. Revisar la errata y la descripción de sustituciones en el manuscrito.
- **R1-m5 y R1-m6, en curso.** Criterios de selección registrados con identidad, cadena, cobertura TM, estado, constructo y calidad. La selección de cadena se audita por correspondencia, incluida la cadena E de 7WUJ. Se comprobaron 277 índices de distancia. El generador histórico de distancias requiere consumir la selección validada cuando se regeneren los derivados.
- **Siguiente paso.** Resolver los nueve casos con discrepancia y adquirir los tres modelos pendientes. La terminal devolvió un error DNS para los proveedores de coordenadas. Descargar referencias por estado, congelar criterios de aceptación y preparar paneles pareados antes de Transept. Revisar numeración genérica y topología en la Fase 3, y regenerar los derivados afectados en la Fase 4.

### Fase 3 · Referencias GPCRdb numeradas y topología · 18/12/2026

**Responsable de ejecución:** ChatGPT. **Evidencia:** `GPCRdb/audit/phase3/` y `scripts/audit_references_phase3.py`.

- **R1-M3 y R1-m1.** Se archivaron 12 exportaciones oficiales con fecha UTC y SHA-256. Se verificaron 72.879 correspondencias residuo–número genérico para 316 receptores y se generaron vistas TM1–TM7 y TM1–TM7 con H8 anotada en los 15 paneles. H8 tiene posiciones numeradas en 307 receptores. Se conservaron los esquemas nativos disponibles y el esquema que GPCRdb devuelve para el panel T2. Se cotejaron 284 secuencias en las referencias históricas. La de AGRV1 tiene 5.061 residuos frente a 6.306 en el FASTA y se omitió su correspondencia de columna histórica. Las referencias completas contemporáneas de los seis paneles nuevos quedan pendientes. La exportación oficial carece de etiqueta visible de release.
- **R1-m2.** Se contrastó el núcleo TM numerado con 314 topologías DeepTMHMM, incluidas 30 recuperadas por secuencia idéntica del conjunto histórico ampliado. Coincidió con membrana el 71,2 % de los residuos TM numerados. Se contrastaron límites completos con DeepTMHMM en 15 controles, con Jaccard mediano de 0,716. Se obtuvieron límites GPCRdb para `opsb_human` y `opsr_human`; sus predicciones DeepTMHMM quedan pendientes. Faltan límites completos GPCRdb para el resto de receptores.
- **Fase 2 en paralelo.** Se verificaron diez pares activos/inactivos predichos por GPCRdb con secuencia idéntica al FASTA, incluidos `aa3r_human`, `celr2_human` y `celr3_human`. Para MCHR1, se cotejó el par experimental 8WWK/8YNS y se identificaron 222 de 228 posiciones TM numeradas con Cα en ambas estructuras. AGRV1 conserva referencias de secuencia y numeración. Queda pendiente una representación con cobertura 7TM y evidencia de estado. R1-M4 continúa en curso hasta completar la validación de los paneles por estado. `GPCRdb/audit/phase2/state_pairs/` registra las fuentes, las comparaciones y los límites de uso.
- **Siguiente paso.** Aprobar los criterios estructurales por panel, resolver el alcance de AGRV1 y las referencias completas restantes. Regenerar los derivados y baselines afectados en la Fase 4 una vez aprobadas las entradas.
