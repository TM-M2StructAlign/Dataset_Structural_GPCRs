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
| R1-M1 | Ampliar familias Class A; justificar exclusiones incluidas orphan y odorantes | Inventario activo de 316 secuencias/15 paneles, clasificación de la captura GPCRdb, README y manuscrito revisado | Justificación de alcance verificada y aprobada por el autor; conciliación completa de GPCRdb y respuesta editorial final pendientes. |
| R1-M2 | Eliminar subconjuntos de 19 de la versión activa, usar paneles completos | GPCRdb/audit/phase1/retired_paths.csv, baselines e inventario activo | Verificado en datos locales. Pendiente actualización editorial. |
| R1-M3 | Referencias de secuencia completa y máscaras numeradas TM1–TM7/H8 cuando aplique | 15 FASTA, 30 vistas numeradas, mapas de residuos y auditoría de cobertura/procedencia | Verificado y atendido: 315/316 filas recuperan la secuencia completa; AGRV1 es la única excepción parcial de origen GPCRdb, explicitada y excluida de métricas globales que requieren cobertura completa. Los 316 receptores mantienen referencias numeradas. |
| R1-M4 | Auditar estados de activación y decidir paneles estructurales compatibles | Tabla por receptor/modelo, evidencia, limitaciones y política de selección | Avance sustancial: 625 modelos auditados; 302 pares exactos; 220 pares pasan un filtro geométrico descriptivo. Nueve alternativas exactas de los 11 holds; MCHR1 y AGRV1 delimitados. Derivados de la cohorte de 220 pares regenerados y verificados (440 matrices/índices, 440/440 mapeos NUMBERED); pendientes validación científica independiente, baselines y piloto experimental. |
| R1-M5 | Renombrar raíz a Data y carpeta GPCRdb_reference_alignments | Árbol actualizado y tests de rutas | Cambio local verificado con Transept. Pendiente registro editorial y prueba de flujos Linux. |
| R1-m1 | Registrar fecha/versión GPCRdb | Manifest con fecha, versión, consulta y hash | Fecha UTC y hashes de la nueva extracción verificados. Release no visible en la exportación. |
| R1-m2 | Contrastar DeepTMHMM y topología GPCRdb; justificar selección | Tabla de concordancia, mapeo y método | Comparación del núcleo TM para 314 receptores. Límites completos cotejados en 15 controles. |
| R1-m3 | Corregir cm12_human por cml2_human | Búsqueda y validación de ID | Identificador verificado en los datos. Pendiente corrección editorial. |
| R1-m4 | Verificar npy6r_human/Q99463 y sustituciones estructurales | Registro AFDB/RCSB, mapa, texto corregido | Modelo local Q99463 verificado. Pendiente corrección editorial y decisión estructural. |
| R1-m5 | Criterio estructural sin preferencia X-ray injustificada | Ranking reproducible, cobertura/calidad/estado | En curso. Política de selección documentada. |
| R1-m6 | Identificar cadena receptora | Mapa secuencia-cadena, cobertura y motivo | En curso. Cadenas y cobertura auditadas en el inventario local. |
| R1-m7 | Estandarizar FASTA | Validación de IDs, secuencia sin gaps y longitud alineada | Pendiente |
| R1-m8 | Aclarar propósito y método RMSD | Script, parámetros, cobertura, estados y descripción | Verificado en auditoría local. Pendiente actualización editorial. |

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

### Fase 4 · Piloto técnico de derivados y puntuación · 18/12/2026

**Responsable de ejecución:** ChatGPT. **Base del dataset:** `6718109`. **Transept-core:** `develop-joel` en `50ce3074a76941154fd268ef1f875d2ad65f6ff5`. **Evidencia:** `GPCRdb/audit/phase4/`.

- Se seleccionó un piloto de la subfamilia de receptores de hormonas glucoproteicas con FSHR, LHCGR y TSHR. Se recuperó el par de LHCGR de GPCRdb y se verificaron sus 699 residuos en ambos estados. Se prepararon dos condiciones pareadas con seis PDB, seis matrices Cα y seis índices, secuencias y topologías idénticas entre condiciones y trazabilidad de cada modelo.
- El lector y el evaluador originales de Transept-core verificaron los seis mapeos con identidad y cobertura Cα completas. Se puntuaron seis alineamientos por estado. Se regeneró un control secuencial por estrella centrada en LHCGR y se usaron cinco proyecciones históricas para verificar carga. MUSCLE v5.3 presentó un fallo de DLL en Windows. El control obtuvo SOPwTP 5496 en ambas condiciones y lDDT 0,854290 y 0,828081. Los valores dependen de las coordenadas y métodos de predicción de entrada.
- La evaluación externa reprodujo los 649 pares evaluables de GPCRdb en TM1–TM7 para los seis alineamientos. Como controles negativos, un desplazamiento redujo el F1 a 0,335925 y el cargador rechazó un índice alterado. Se reprodujeron 44 archivos byte por byte y se verificó la integridad de los datos históricos.
- El piloto verifica carga y puntuación antes de regenerar los derivados en producción. Sigue pendiente fijar los criterios y la composición de los paneles por estado, regenerar los baselines de novo afectados y verificar el ejecutable completo para la campaña de Transept. `panel_regeneration_inventory.csv` deja las condiciones de regeneración para los 15 paneles.

### Fases 2 y 4 — Selección y derivados de las 32 altas de Class A — 18/12/2026

- **Fase 2, R1-M4 y R1-m6.** Se archivaron los 64 modelos de GPCRdb con fecha 2024-05-15 y etiquetas activa e inactiva. Se seleccionaron 31 pares con identidad completa de la cadena A y cobertura de todas las posiciones numeradas de TM1–TM7. Ambos modelos de GPCRdb para OPSR tienen L153 y S180, frente a M153 y A180 en el FASTA. Se seleccionó el control de AlphaFold DB P04000, con identidad de 364/364 y estado indeterminado. La comparación pareada de Retinal queda con seis receptores. Fuentes y hashes en `GPCRdb/audit/phase2/class_a_selection/`.
- **Control de estado.** En 25 pares, las dos separaciones diagnósticas Cα de 3x50 a 6x34 y a 6x30 aumentan al menos 0,5 Å en el activo. En `gp132_human` y `p2ry2_human` ambas disminuyen más de 0,5 Å. `hcar3_human`, `gpr68_human`, `p2ry4_human` y `sucr1_human` muestran diferencias pequeñas o mixtas. Se mantienen las etiquetas de origen y se registran las seis revisiones en `paired_state_diagnostics.csv`. La validación científica de los estados continúa abierta.
- **Fase 4, derivados.** Se generaron 63 matrices Cα e índices para 31 modelos activos, 31 inactivos y un control OPSR de estado indeterminado. Se cotejaron 8.223.596 valores de distancia con los PDB y se reprodujeron 247 archivos byte a byte. El lector verificado de Transept-core `50ce3074a76941154fd268ef1f875d2ad65f6ff5` confirmó identidad y cobertura de 1,0 en 50 mapeos correspondientes a cinco paneles y dos estados. Se generaron siete controles de novo por estrella con BLOSUM62 y se puntuaron las diez condiciones habilitadas. Evidencia en `GPCRdb/audit/phase4/class_a_new/`. El conjunto de 284 secuencias históricas y sus derivados del índice de Git se conservan.
- **Pendientes.** Completar DeepTMHMM para OPSB y OPSR. Con OPSB se habilita el Retinal pareado y OPSR requiere además resolver el par GPCRdb discrepante para entrar en la comparación de estados. Completar los baselines previstos del protocolo y resolver los casos geométricos antes de congelar los paneles. Los ZIP de coordenadas carecen de PAE. La campaña experimental y las observaciones editoriales asociadas siguen abiertas.

### Integración en el árbol principal de GPCRdb — 18/12/2026

- **R1-M1, R1-M4 y R1-m6.** Se instalaron las entradas de las 32 altas de Class A directamente en `GPCRdb/sequences/tmregions/`, `GPCRdb/alphafold_pdb/`, `GPCRdb/distances/` y `GPCRdb/precomputed/`, junto a sus FASTA ya existentes. Se eligieron como entrada principal 31 PDB etiquetados como inactivos por GPCRdb y el PDB exacto de AlphaFold DB de OPSR con estado indeterminado. Se instalaron los conjuntos independientes pareados de 31 receptores en `GPCRdb/conditions/active/` y `GPCRdb/conditions/inactive/`. Retinal conserva siete receptores en la raíz principal y seis en cada condición pareada. `GPCRdb/structural_inputs.csv` enlaza rutas, estado de origen y hashes.
- **R1-m2 y R1-M3.** Las topologías integradas de las altas incluyen 30 entradas DeepTMHMM y dos máscaras provisionales de los límites curados TM1–TM7 de GPCRdb para OPSB y OPSR. En estas máscaras, las posiciones fuera de las siete hélices reciben el código U. Fuente y límites en `GPCRdb/sequences/tmregions/topology_sources.csv`. Se propagaron al directorio activo de referencias las 30 vistas numeradas con sus mapas para los 15 paneles. Se reprodujeron byte a byte los 67 archivos de la auditoría de Fase 3.
- **Validación.** Transept-core `50ce3074a76941154fd268ef1f875d2ad65f6ff5` leyó las 94 entradas estructurales instaladas, todas con mapeo `NUMBERED`, identidad y cobertura de 1,0. El evaluador puntuó 18 combinaciones de panel y raíz con el control secuencial. Los informes se guardaron en `GPCRdb/audit/phase4/installed_class_a/`. Se verificaron los 316 FASTA por pertenencia y las rutas y hashes de las entradas nuevas, con instalación repetible mediante `scripts/install_class_a_inputs.py`.
- **Pendientes.** Generar las dos predicciones DeepTMHMM de Retinal, resolver los seis casos geométricos y el estado de OPSR, y regenerar los baselines del protocolo antes de congelar la release experimental. Se conservan los resultados históricos y la selección por estado como evidencia local.

### Fase 5 — RMSD y control de calidad — 18/12/2026

- **R1-m8, auditoría local verificada.** Se inventariaron 32 matrices históricas, 16 de Caretta y 16 de mTM-align. Se reprodujeron los 6.811 valores pareados de Caretta a cuatro decimales y los 16 valores de RMSD de núcleo común de mTM-align a partir de `cc.pdb`, con una diferencia máxima de 0,000041 Å. El RMSD global de los logs de `classB2` y `classB2_19` es indefinido. Se conservó el contenido original de `Tests/` y se documentó la diferencia entre las matrices pareadas de ejecución, la salida global y el RMSD de núcleo común.
- **Control nuevo.** Se calcularon 31 comparaciones de los modelos activo/inactivo del mismo receptor, 198 comparaciones dentro de la misma condición y panel, y un control experimental de MCHR1. El ajuste de Kabsch sobre 222 de 228 Cα numerados de TM1–TM7 en las cadenas R de 8WWK y 8YNS dio 2,4054 Å. Se conservaron los recuentos, la cobertura, las fuentes de estado y los hashes. Los valores se usan como diagnóstico estructural. El manuscrito y la respuesta al revisor deben describir el uso y las limitaciones de RMSD.
- **Auditoría del árbol principal.** Los 316 FASTA y topologías en los 15 paneles coinciden con la secuencia y el orden del manifiesto. Se encontraron 314 PDB, 305 correspondencias Cα exactas a secuencia completa, 312 coberturas TM completas sobre la topología de entrada y 309 pares matriz/índice con numeración concordante. Persisten nueve discrepancias de cobertura, secuencia o isoforma y dos PDB sin instalar, `celr2_human` y `celr3_human`. Evidencia en `GPCRdb/audit/phase5/` y procedimiento en `scripts/audit_rmsd_phase5.py`.

### Fase 6 — Rutas y versión candidata — 18/12/2026

- **R1-M5.** Se renombró `GPCRdb/` a `Data/` y `reference_alignments/` a `Data/GPCRdb_reference_alignments/`. La comprobación SHA-256 confirmó que los 2.463 archivos conservaron sus bytes durante ambos movimientos. Los directorios distinguen el benchmark integrado de las referencias procedentes de GPCRdb. La etiqueta histórica `v1.0.0` permanece en `75287f1da907248aa29b8fb5adf17a4c63891797` y `Tests/` conserva su contenido.
- **Portabilidad.** Se cambiaron a rutas relativas las 102 entradas de baselines históricos y las 18 listas históricas de mTM-align y MUSTANG. Sus registros de ejecución y composición se conservaron. Se añadieron 12 listas para los seis paneles nuevos. Los scripts localizan `Data/` desde el checkout y aceptan `BENCHMARK_DATA_ROOT` para otra ubicación. El verificador de la candidata confirmó 15 paneles, 316 receptores, 30 vistas numeradas, 94 entradas estructurales y el inventario de 2.476 archivos, excluido el propio manifiesto. Evidencia en `Data/audit/phase6/`.
- **Compatibilidad.** Transept-core `50ce3074a76941154fd268ef1f875d2ad65f6ff5` confirmó 94 cargas estructurales y 18 puntuaciones desde la raíz nueva y sus dos conjuntos pareados. Se reprodujeron 67 archivos de Fase 3 y cinco CSV de Fase 5 desde `Data/`. Los flujos Linux quedaron actualizados en el repositorio y su ejecución requiere comprobación en un entorno Bash operativo. El ejecutor externo de Azure debe adoptar las rutas documentadas en su próxima validación.
- **Versión.** Se preparó una candidata local para la versión propuesta v2.0.0, sin asignar tag ni DOI nuevo. La congelación requiere decidir los 11 casos estructurales, las dos topologías DeepTMHMM de Retinal, la validación científica de los estados, el alcance de las referencias y baselines, y la aprobación de autores. La explicación editorial del cambio de rutas se incorporará en la Fase 7.

### Fase 7 — Manuscrito revisado y respuesta punto por punto — 18/12/2026

- **Fuentes cotejadas.** Manuscrito presentado DIB-D-26-03030, informe completo de Reviewer 1 (cinco observaciones mayores y ocho menores), repositorio del manuscrito `JOELITO07/TM-M2StructAlign_Dataset_paper` en `737bd26ff5a11041f4390393de16de42263daa60` y candidata del benchmark en `ca1fdf5a71c813765fa01331fec99df9f038a6a4` antes del ajuste local de FASTA. Se conservaron las secciones de Data Article, los autores y las contribuciones del manuscrito. El DOI original se identifica exclusivamente con v1.0.0.
- **Entregables.** `DIB-D-26-03030_Revised_Manuscript.docx`, `DIB-D-26-03030_Manuscript_Source.zip` (fuente LaTeX, bibliografía y versión editable) y `DIB-D-26-03030_Response_to_Reviewer.docx` (13 respuestas en inglés con la observación original, localización y evidencia). Las secciones revisadas incorporan la composición de 316 receptores en 15 paneles, referencias numeradas, topología, selección de cadenas y estados, procedencia estructural, RMSD, y rutas verificadas. Redacción y aprobación final corresponden a los autores.
- **R1-m7.** Se normalizaron localmente los FASTA activos de `Data/precomputed/` a una línea alineada por registro. Cambió el ajuste de línea en 78 de 128 archivos. Se conservaron las cabeceras, el orden, las letras y los huecos de los 4.078 registros. El informe `Data/audit/phase7/precomputed_fasta_audit.csv` documenta rectangularidad y unicidad de IDs, 51 archivos con un conjunto de IDs distinto del panel y nueve con alguna discrepancia para IDs compartidos. Los contenidos y artefactos históricos de ejecución se mantienen como evidencia. `scripts/normalize_precomputed_fasta.py --check` y `scripts/verify_release_candidate.py` pasaron tras regenerar el inventario de 2.477 archivos.
- **Estado editorial de los comentarios.** R1-M2 y R1-M5 quedan incorporados en datos y manuscrito, con la ejecución Bash de los flujos migrados pendiente. R1-m1, R1-m2 y R1-m8 se documentan con los alcances de sus auditorías. R1-m3 y R1-m4 corrigen los identificadores y la afirmación de sustitución experimental. R1-m5 y R1-m6 incorporan el criterio de cobertura y correspondencia para seleccionar modelos y cadenas. R1-M1, R1-M3 y R1-M4 quedan respondidos con límites explícitos de representación, referencias completas y estados conformacionales.
- **Antes de reenviar.** Confirmar la aprobación de autores y el alcance de publicación, congelar y depositar la versión revisada con un acceso citable, verificar estados y resolver los 11 casos estructurales, las dos topologías DeepTMHMM de Retinal, las referencias completas nuevas y los baselines del protocolo según el alcance acordado. Los borradores y la normalización se prepararon sin cambios públicos ni envío editorial.


### Actualización — Topologías Retinal OPSB/OPSR — 20/12/2026

- Se recibió el resultado batch de DeepTMHMM del panel Retinal (predicted_topologies.3line, aportado por el autor).
- Se sustituyeron las entradas provisionales GPCRdb_TM1_TM7_mask de opsb_human y opsr_human por registros etiquetados DeepTMHMM_exact_sequence en Data/sequences/tmregions/Retinal_predicted_topologies.3line.
- Se actualizaron ambas filas en Data/sequences/tmregions/topology_sources.csv. Las secuencias OPSB/OPSR conservaron sus SHA-256 originales; las longitudes secuencia/topología son 345/345 y 364/364, respectivamente, y cada topología contiene siete segmentos M.
- Verificación posterior del archivo completo: siete registros Retinal; las siete parejas secuencia/topología tienen longitudes idénticas y siete segmentos M. Las otras cinco entradas se conservaron.
- Evidencia de procedencia: Data/audit/phase3/sources/retinal_deeptmhmm_2026-12-20_README.md.
- Commits en master: topologías e26dd14c9b7b86378932febfeda6e36fce50a02e; metadatos 5809d360914339a2a95a84e0366c2cc90154d84e.
- Estado: las dos topologías provisionales quedan sustituidas. No implica por sí solo el cierre de las restantes validaciones estructurales ni la aprobación editorial.

### 20/12/2026 — R1-M1 · Criterios de inclusión y exclusión: decisión aprobada y documentada

- **Decisión del autor.** Mantener el alcance de 316 receptores humanos en 15 paneles (284 históricos + 32 altas de Melatonin, Nucleotide, Steroid, Alicarboxylic acid, Retinal y Proton). La observación mayor R1-M1 admite una exclusión debidamente justificada de Orphan de Class A y O1/O2. Se aprueba no incorporar estos grupos en esta revisión.
- **Justificación de Orphan de Class A.** Su integración exigiría una revisión individual de la clasificación y la agrupación por homología, en lugar de tratar toda esa categoría heterogénea como un único panel de alineamiento. O1 y O2 son clases olfativas independientes y requieren paneles específicos; V1 queda fuera del diseño de paneles seleccionado y los registros sin clasificación requieren aclaración antes de su asignación. Son decisiones de alcance, no exclusiones por carencia de secuencias o modelos estructurales. No se excluye globalmente a los huérfanos: los siete registros de Class C Orphan siguen incluidos. Los resultados no deben generalizarse a los grupos omitidos sin validación adicional.
- **Evidencia verificada.** Cruce por identificador único de `Data/sequences/manifest.csv` (blob `8b129879009027ada174fdad4ce2231fb5bf6057`) y la captura del 18/12/2026 en `Data/audit/phase1/models.tsv` (blob `b23fc05dc60f3b59997f559de74f2bcf7becf145`): 802 IDs distintos en la tabla de modelos; 76 A/Orphan, 57 O1, 350 O2 y 5 Unclassified fuera del conjunto activo; 7 C/Orphan incluidos. V1 no consta en la captura y no se cuantifica. Estos recuentos no constituyen un censo humano exhaustivo ni una reconciliación de accesiones/isoformas.
- **Manuscrito.** Se actualizaron las secciones Value of the Data, Experimental Design, Materials and Methods (1. Receptor selection and sequence acquisition) y Limitations en Word y LaTeX, rama master de `JOELITO07/TM-M2StructAlign_Dataset_paper`, commit `23e9b944da00778d5163b470855602e0a036f6d5`. El Word se renderizó y se revisaron las secciones modificadas. La compilación LaTeX no pudo ejecutarse por falta del formato pdflatex en el entorno; se verificó la identidad del texto de ambas versiones.
- **Dataset.** El README principal incorpora la sección *Inclusion and exclusion criteria*, con los criterios, el motivo por grupo y referencia al inventario existente. Por decisión del autor no se crean ni modifican archivos de `Data/audit/`, FASTA, PDB, .3line, alineamientos, matrices ni manifiestos. El alcance de R1-M1 queda justificado documentalmente; la conciliación exhaustiva de GPCRdb y la respuesta editorial final quedan fuera de esta intervención. No se realiza depósito nuevo en Zenodo ni envío del artículo.

### 20/12/2026 (21/12/2026 UTC) — R1-M3 · Cobertura de las referencias GPCRdb y excepción AGRV1

- **Acción.** Se obtuvieron seis alineamientos de secuencia completa de GPCRdb por API REST, consultando los identificadores exactos de cada panel sin restricción de segmentos: Melatonin (2), Nucleotide (12), Steroid (2), Alicarboxylic_acid (5), Retinal (7) y Proton (4). Los 32 registros recuperan exactamente la secuencia FASTA del benchmark después de eliminar los huecos. Se conservan los nueve alineamientos históricos y se añaden seis FASTA, con el orden del manifiesto, sin cambiar caracteres alineados.
- **Resultado.** 15/15 paneles tienen un alineamiento de referencia de secuencia completa (uno contiene una fila parcial); 315/316 receptores recuperan la secuencia íntegra, y los 316 conservan sus referencias numeradas. Se confirmaron 30 vistas TM1–TM7 y TM1–TM7+H8; H8 solo donde existe anotación. No se modifica el conjunto de 316 proteínas ni se regeneran estructuras, topologías o alineamientos de los métodos de comparación.
- **AGRV1 (Q8WXG9).** La ficha de proteína y el servicio de residuos de GPCRdb recuperan los 6.306 aminoácidos del FASTA. Tanto el alineamiento histórico Class B2 como una nueva consulta de sus 33 miembros devuelven para AGRV1 el sufijo exacto 1246–6306 (5.061 aminoácidos); la consulta específica N-term también omite las posiciones 1–1245. Los 1.245 residuos N-terminales no tienen números genéricos. Se preservan las 159 posiciones numeradas TM1–TM7 y 13 de H8 verificadas. La fila histórica queda señalada como parcial; no se inventan columnas y AGRV1 no es elegible para métricas que requieran la referencia de secuencia completa. El resto de entradas no cambia.
- **Evaluación.** Las referencias numeradas son la base principal de evaluación estructural en regiones comparables. Las referencias full-sequence se distribuyen como recurso descriptivo/complementario; los extremos y bucles sin número genérico no constituyen un gold standard. La excepción no invalida las referencias numeradas de AGRV1. No se afirma cobertura global 316/316.
- **Evidencia.** `Data/audit/phase3/full_length_2026-12-21/`: diez respuestas originales de GPCRdb, manifiesto de origen con URL, fecha/hora UTC y SHA-256, tablas de validación por panel y receptor y script `validate.py`. Ejecución de validación reproducida y verificador de release candidato superado (15 paneles, 316 secuencias, 30 referencias numeradas, 102 rutas de baselines, 94 entradas estructurales y 2.499 archivos de Data). Se actualizó el inventario de archivos para incluir los nuevos artefactos y reflejar las correcciones Retinal ya publicadas.
- **Manuscrito.** Word y LaTeX actualizados en `JOELITO07/TM-M2StructAlign_Dataset_paper`, rama master, commit `43dd31b2450e900fea156b933e7f3a8949650b3f`. Incluyen procedencia de las seis referencias, cobertura 315/316 y limitación AGRV1. Word renderizado y revisado. Compilación LaTeX no verificada por la dependencia ausente indicada anteriormente.
- **Respuesta propuesta al revisor (R1-M3).** We agree that generic residue numbering provides the appropriate structural reference for comparable GPCR positions. We now supply TM1–TM7 and TM1–TM7+H8 reference views for all 15 panels (H8 where annotated) alongside full-sequence GPCRdb alignments. All 32 newly added rows recover the exact benchmark sequence, and 315 of 316 rows are complete overall. The sole partial reference, AGRV1, is explicitly flagged because the GPCRdb alignment omits 1,245 unnumbered N-terminal residues. Numbered positions remain verified and this row is excluded from analyses requiring exact full-length reference recovery. The full-sequence alignments are supplementary, not a structural gold standard for unnumbered regions.
- **Estado:** R1-M3 verificado y atendido documentalmente según el alcance acordado; la excepción AGRV1 se conserva como limitación explícita. No se han depositado versiones en Zenodo ni enviado el artículo. La revisión y aprobación final de la respuesta editorial corresponden a los autores.



### 20/12/2026 (21/12/2026 UTC) — R1-M4 · Auditoría integral y cohorte estructural por estado

- **Alcance autorizado.** Conservar los 316 FASTA en los 15 paneles, las topologías y los artefactos históricos. Las comparaciones controladas se realizan dentro de cada panel y etiqueta de origen, y se excluyen de la cohorte pareada los casos sin evidencia suficiente; esto no elimina las secuencias del benchmark.
- **Inventario vivo y verificación.** Se consultó el catálogo de modelos y servicio experimental de GPCRdb. El mapa numerado confirma los alias crfr1→crhr1, crfr2→crhr2 y gp158→mglyr. De 316 receptores, 311 tienen ambos estados etiquetados, dos solo activo, uno solo inactivo, dos ninguno. Se descargaron los 625 ZIP del catálogo: 607 modelos reproducen el SHA-256 de toda la secuencia FASTA con un Cα por posición de cadena A y todas las posiciones numeradas TM1–TM7; 302 receptores presentan ambos modelos exactos. Los 18 modelos discrepantes se conservan como registros de auditoría, no como entradas aceptadas.
- **Criterio geométrico.** Se normalizó la parte estructural de la numeración genérica dentro de cada clase. Se requiere incremento activo–inactivo de al menos 0,5 Å para 2x46–6x37 en A/B/C o 2x44–6x31 en F; en Class A, además, 3x50–6x34 y 3x50–6x30. Se trata de un filtro descriptivo conservador, no de un clasificador de activación validado. GPCRdb usa perfiles más amplios en la región intracelular. Resultado: 220 pares pasan, 47 muestran cambios pequeños o invertidos, 11 no tienen sitios diagnósticos completos, 24 pares T2 se retienen fuera del análisis por falta de un criterio específico, y 14 receptores no tienen un par exacto. Se excluyen 96 receptores de la cohorte, no del recurso de secuencias.
- **11 casos individuales.** ADRB1, NPY4R, FSHR, TSHR, OXER1, CELR1, CELR2, CELR3 y AGRG4 tienen 18 PDB alternativos con identidad completa y cobertura de todas las posiciones TM numeradas. Los hashes canónicos coinciden con los ZIP ya archivados en Fase 2. ADRB1, NPY4R, FSHR, TSHR, CELR1, CELR2 y AGRG4 pasan el filtro; OXER1 y CELR3 requieren revisión geométrica. MCHR1 conserva el control experimental 8WWK/8YNS (222/228 Cα TM numerados y RMSD 2,4054 Å según Fase 5), no es una estructura completa pareada. AGRV1 no presenta un par de modelos humanos en el catálogo, ni cobertura del núcleo TM en el PDB primario; queda como recurso de secuencia y referencia numerada. Los 11 holds están justificados individualmente; no se modifican los PDB primarios ni se sustituyen matrices con coordenadas incompatibles.
- **Evidencia reproducible.** Data/audit/activation_state_2026-12-20/: dos capturas de fuente comprimidas, disponibilidad de 316 registros, auditoría de 625 modelos, 316 decisiones, 440 filas de la cohorte, 18 alternativas y decisiones individuales. Los scripts reproducen la descarga y selección y permiten recuperar coordenadas completas en directorios separados active/inactive, verificando SHA-256. Se ejecutó localmente la recuperación de los 440 PDB seleccionados y los 18 alternativos (todos con hash correcto). La cohorte no es todavía un root ejecutable de Transept: deben regenerarse matrices, índices y baselines para la nueva composición.
- **Manuscrito y README.** Se documentan los resultados, la restricción de comparaciones por estado y la diferencia entre evidencia de predicción y confirmación experimental; se sincroniza la descripción de las topologías Retinal ya corregidas. El catálogo experimental identifica candidatos adicionales, que no se aceptan automáticamente sin mapeo de constructo.
- **Estado de R1-M4:** avanzado, no cerrado científicamente como uniformidad de activación de los 316 receptores. La selección descrita permite análisis exploratorios por etiqueta y geometría, pero requiere validación adicional con perfiles intracelulares/referencias experimentales específicas por clase, así como regeneración y verificación de derivados para Transept. No se crea DOI ni versión Zenodo y no se envía el manuscrito.


### 20/12/2026 (21/12/2026 UTC) — R1-M4 · Regeneración de matrices e índices para Transept

- **Alcance autorizado.** Generar derivados de las 440 coordenadas (220 receptores, 14 paneles, una condición activa y una inactiva por receptor). Conservar las 316 secuencias originales, sus topologías y los derivados históricos. Del artículo DIB se autoriza modificar únicamente el archivo LaTeX; Word queda intacto en esta intervención.
- **Regeneración completada.** Se generaron 440 matrices cuadradas de distancias euclidianas Cα de secuencia completa en Å, limitadas a 50 Å con cuatro decimales, y 440 índices de residuos 1-based. Total: 180.933.216 valores matriciales y 228.432 posiciones. Cada PDB coincide con la secuencia y numeración canónicas. Se conservaron el FASTA y las anotaciones DeepTMHMM de los miembros seleccionados en el mismo orden para ambos estados. Se verificaron todas las matrices mediante relectura independiente, simetría, diagonal cero, rango, dimensión y concordancia de coordenadas; error máximo absoluto de redondeo 0,00005 Å. Se reprodujeron exactamente los hashes de matrices e índices de 50 PDB únicos presentes en 75 registros estructurales previos.
- **Compatibilidad verificada con Transept-core.** Rama develop-joel, commit `50ce3074a76941154fd268ef1f875d2ad65f6ff5`, Java 21.0.13.1. Se compilaron los lectores, cargador y dependencias originales y se ejecutó la prueba con MappingPolicy.VERIFIED sobre los 28 paneles/estado: 440/440 mapeos NUMBERED, identidad y cobertura 1,0. No se ejecutó la campaña de optimización ni un test Maven integral.
- **Evidencia y distribución.** `Data/audit/state_distances_2026-12-20/` contiene los manifiestos por modelo y panel, hashes, logs, comparación de derivados anteriores, scripts reproducibles y el archivo comprimido con los 440 índices reales y los 56 FASTA/3line de ambos estados (496 archivos). Las matrices se generaron y validaron localmente; por su volumen de 1.443.956.152 bytes no se versionan los CSV crudos en GitHub. El generador y verificador reproducen el árbol completo separado y permiten comprobar cada SHA-256 publicado. Se actualiza el README y el inventario de integridad. No se cambian estructuras primarias, matrices previas ni afiliaciones de panel.
- **Manuscrito.** Se actualizan exclusivamente las secciones LaTeX de distancias estructurales y limitaciones, con los resultados comprobados y la política de distribución reproducible; no se modifica Word.
- **Estado.** Derivados y compatibilidad del cargador completados para la cohorte descriptiva de 220 pares; no implica confirmación experimental de los estados. R1-M4 conserva pendiente la validación científica independiente. Antes de la campaña de Transept, regenerar semillas y baselines de la nueva membresía y validar el flujo de puntuación/optimización extremo a extremo. No se crea release/DOI ni se envía el manuscrito.


### 20/12/2026 — R1-M4 · Distribución descomprimida de índices de Transept

- **Decisión del autor.** Publicar los 440 índices CSV descomprimidos en el repositorio del dataset, conservando el archivo comprimido de respaldo. Los índices son obligatorios junto con cada matriz para el cargador estructural de Transept-core; sin ellos, el estado es MISSING_FILES.
- **Evidencia.** Se comprobaron los SHA-256, tamaños, numeración 1-based y correspondencia con el manifiesto original de los 440 índices (220 por estado, 885.750 bytes en total). En el árbol Git preparado se verificaron los 440 SHA de blobs y tamaños antes de publicar. Se colocan en `state_screened_transept/{active,inactive}/distances/{panel}/{id}_idx.csv`, fuera del árbol Data original. El archivo de atributos conserva los finales LF de los derivados.
- **Matrices y ejecución.** Las 440 matrices ya generadas y verificadas (1.443.956.152 bytes) permanecen reproducibles localmente, no añadidas por esta intervención: el canal Git directo no está disponible y no se publica una carga masiva sin un mecanismo apropiado. Los scripts generan el árbol completo en un directorio nuevo vacío, `state_screened_transept_generated`, sin sobrescribir el árbol versionado de índices. Después de verificar los hashes, el usuario puede ejecutar Transept desde ese directorio o copiar los derivados junto a los índices. La carpeta publicada de índices sola no es un root ejecutable.
- **Alcance.** No se alteran las coordenadas o secuencias originales, la selección por estados, los índices históricos, ni Word o LaTeX del artículo. Se conserva el estado científico de R1-M4 y las tareas de baselines y evaluación extremo a extremo.

### 20/12/2026 — R1-M4 · Identificadores conformacionales compatibles con Transept-core

- **Decisión del autor.** Mantener intactos los 15 paneles originales (316 receptores) y añadir 28 identificadores, `{panel}_active` y `{panel}_inactive`, para 14 paneles pareados (220 receptores por estado). Class T2 no se duplica. Transept utiliza `--data-root Data --dataset <identificador>`, con `Data/distances/<identificador>/` y `Data/alphafold_pdb/<identificador>/`; no se requiere cambiar el motor. La carpeta externa de índices publicada anteriormente se elimina al trasladar sus 440 blobs al árbol Data.
- **Archivos locales verificados.** Se instalaron 440 PDB, 440 matrices y 440 índices por nombre de dataset; se comprobaron los SHA-256 originales íntegros, los pares de índices y los 56 FASTA/.3line. Se crearon 28 GFF3 derivados de las topologías, 28 referencias full-length restringidas y 56 vistas numeradas con 56 mapas de columnas, manteniendo las correspondencias originales y la composición exacta de receptores. En el nuevo árbol los archivos comunes de cada par son idénticos. No se alteró la fuente ni se añadieron receptores.
- **Publicación parcial de archivos grandes.** Se reutilizan los 440 índices y los blobs exactos ya disponibles de 56 PDB y 56 matrices. Quedan 384 PDB y 384 matrices que están completos/verificados localmente pero no se transfieren por el conector; el instalador reproducible los coloca en Data en su nombre definitivo y rechaza cualquier discrepancia. No presentar la distribución remota como root completo hasta completar la instalación. La auditoría original y el comprimido de respaldo permanecen.
- **Precomputed.** Tres paneles conservan la membresía y los hashes FASTA/topología; 16 archivos (ocho históricos duplicados por estado) son reutilizables. Se distribuyen 92 proyecciones válidas como semillas explícitas `projected_*` (46 originales restringidos y duplicados por estado), no como baselines recalculados ni comparaciones independientes; faltan herramientas/métodos originales en otras 88 combinaciones. Las membresías cambiadas requieren rerun de los métodos reales para baselines. Por instrucción del autor no se copian ni regeneran alineamientos estructurales. No ejecutar experimentos definitivos aún.
- **Evidencia.** `Data/audit/state_named_2026-12-20/`: manifiestos por dataset/modelo/semilla, fuentes de topología y referencia, scripts de instalación y verificación y registro de prueba de los archivos locales. La matriz de observaciones mantiene R1-M4 pendiente de validación científica adicional. No se modifica Word ni LaTeX en esta intervención ni se publica Zenodo.


### 20/12/2026 — R1-M1 · Alineamientos precomputed de los seis paneles originales añadidos

- **Alcance.** Generar alineamientos reales para Melatonin (2), Nucleotide (12), Steroid (2), Alicarboxylic_acid (5), Retinal (7) y Proton (4), 32 receptores en total. Conservar los seis controles center-star y no modificar los 28 paneles conformacionales ni los nueve históricos. Se verificaron los 32 PDB contra sus FASTA completos con Cα consecutivos 1-based y los hashes Git de los insumos de origen.
- **Resultado.** 60/66 combinaciones método/panel verificadas: clustalw 6/6, kalign 6/6, mafft 6/6, muscle5 6/6, tcoffee 6/6, caretta 6/6, foldmason 6/6, mtmalign 6/6, mustang 6/6, usalign 6/6, tmaligner 0/6. Se usaron binarios/paquetes reales, versiones y comandos registrados; Caretta 0.1.2 requirió una adaptación de tipos Path→str solamente para entradas/salidas ProDy, sin cambiar la lógica del alineamiento. El reintento de MUSTANG para Nucleotide completó correctamente. TM-Aligner sigue pendiente por ausencia de ejecutable local verificado; no se enviaron secuencias a un servicio externo.
- **Validación.** Cada FASTA aceptado tiene el conjunto exacto de IDs, secuencias sin gaps idénticas, longitud de filas uniforme y formato normalizado. Se distribuyen como `Data/precomputed/<panel>/<method>_<panel>.fasta`; no se inventaron resultados, no se reutilizó una proyección y no se calcularon objetivos ni se alteró la tabla histórica de puntuaciones.
- **Evidencia.** `Data/audit/class_a_precomputed_2026-12-20/`: manifiesto de cada combinación, insumos y herramientas con SHA-256, logs y alineamientos brutos comprimidos, scripts de instalación/ejecución/validación, resumen y checksums. Por instrucción del autor se pospone la proyección a los conjuntos activo/inactivo; la limitación de estados en R1-M4 permanece. No se modifica Word ni LaTeX ni se publica Zenodo.

---

## Consolidación de estructura funcional y preparación del paquete científico — 20/12/2026

**Autorización del autor:** reorganizar la estructura funcional en `master`, retirar `Data/conditions/` tras migrar sus datos definitivos y eliminar `Data/audit/` del repositorio de datos.

### Reconciliación de `Data/conditions/`

- Se compararon los 222 archivos de `Data/conditions/active/` e `inactive/` con las rutas funcionales de Transept.
- 164 archivos ya tenían una copia idéntica en su ruta funcional.
- 44 archivos no estaban en la ruta funcional y se incorporaron: PDB, matrices `_D.csv`, índices `_idx.csv` y controles precomputed.
- 14 archivos funcionales se actualizaron con la versión de `conditions` después de verificar cobertura de receptores, igualdad de secuencia entre FASTA y topología, y longitud de anotación por residuo. Corresponden a FASTA de Alicarboxylic acid, Nucleotide y Proton, y topologías de Alicarboxylic acid, Nucleotide, Proton y Retinal, en ambos estados.
- Las FASTA y topologías active/inactive de estos paneles fueron comprobadas como idénticas entre estados cuando la composición secuencial es la misma. No se modificaron las estructuras ni las matrices que ya estaban presentes.
- Tras la migración se retiró `Data/conditions/`; sus datos definitivos permanecen en las carpetas funcionales de `Data/`.

### Retirada de `Data/audit/`

- Se comprobó que los PDB y matrices de OPSR de la zona `unassigned` ya tienen copias idénticas en `Data/alphafold_pdb/Retinal/` y `Data/distances/Retinal/`; su secuencia también está en el FASTA funcional de Retinal.
- Los datos finales de los seis paneles nuevos se reconciliaron desde `conditions`; las demás entradas de audit corresponden a snapshots, candidatos históricos, manifiestos, scripts, logs, validaciones o pilotos no incorporados al benchmark activo.
- Se eliminó `Data/audit/` de la rama `master` conforme a la autorización del autor. La carpeta no forma parte del paquete de datos de Zenodo.

### Verificación de compatibilidad Transept

Se contrastó el árbol con las convenciones de Transept-core: `sequences/tmregions/<dataset>_predicted_topologies.3line`, `alphafold_pdb/<dataset>/<id>.pdb`, `distances/<dataset>/<id>_D.csv`, `distances/<dataset>/<id>_idx.csv` y `precomputed/<dataset>/*.fasta`. Los 12 conjuntos state-specific de los seis paneles añadidos tienen cobertura de PDB, matriz e índice para los IDs de sus topologías tras la migración.

**Pendiente y no debe declararse cerrado:** la inspección de otras topologías state-specific y de algunos paneles históricos muestra receptores sin matrices de distancia y/o PDB. La verificación realizada aquí es estática de rutas y cobertura de archivos; no equivale a una ejecución end-to-end del JAR de Transept-core. Se requiere completar esos derivados y ejecutar pruebas reales con `metadata.json` antes de congelar v2.0.0.

### Decisión editorial

No se ha modificado el manuscrito Word ni LaTeX en esta actividad. No se ha creado un GitHub Release ni un depósito Zenodo nuevo. La versión v2.0.0 permanece como candidata hasta completar las pruebas pendientes y la revisión científica final.

### Resultado detallado de verificación estática de Transept — 20/12/2026

La inspección de las 43 topologías de tres líneas contrastó cada ID con las rutas que Transept-core usa. Resultado para los 28 conjuntos state-specific:

- **12/28 completos en el nivel de archivos:** los seis paneles adicionales × active/inactive tienen topología, FASTA, PDB, matriz `_D.csv` e índice `_idx.csv` para todos los receptores.
- **16/28 incompletos:** `classA_001`, `classA_002`, `classA_003`, `classA_004`, `classB1`, `classB2`, `classC` y `classF`, cada uno en active e inactive, tienen receptores sin PDB y/o matrices de distancia. Los índices presentes no sustituyen las matrices.
- Esta comprobación es estática de archivos y rutas. No se ejecutó el JAR de Transept-core ni se generaron `metadata.json`; por tanto, no se declara una prueba end-to-end completada. La campaña de Transept y la congelación de v2.0.0 deben esperar a la regeneración de los derivados faltantes y la prueba real de carga.

### 21/12/2026 — Revisión posterior a v2.0.0 en desarrollo

Base 323fef66b2ed3e33d30196074b21cbf292fcf446. La comprobación actual sustituye el recuento anterior de paneles incompletos. Se validaron 28 paneles, 226 pares con secuencias idénticas y PDB distintos por estado. Transept-core 50ce3074a76941154fd268ef1f875d2ad65f6ff5, Java 21 y política VERIFIED cargaron y puntuaron 130/140 alineamientos estructurales y 140/140 de secuencia. Se conservaron las proyecciones previas. Los nombres, hashes, estados y valores individuales constan en scripts/state_msa/inventory.csv y scores.csv. Quedan 10 combinaciones estructurales pendientes. Esta revisión no modifica el depósito v2.0.0 ni su DOI.
