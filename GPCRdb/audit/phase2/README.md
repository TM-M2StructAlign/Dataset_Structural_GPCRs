# Fase 2 · Auditoría estructural GPCR · 18/12/2026

**Estado.** Auditoría local reproducida para los 316 receptores de la Fase 1. Continúa abierta la validación de estados para formar los paneles experimentales de Transept.

| Resultado | Receptores |
| --- | ---: |
| PDB histórico en `GPCRdb/alphafold_pdb` | 282 |
| PDB provisional recuperado para las altas de Fase 1 | 31 |
| Sin coordenadas locales | 3 |
| Secuencia del PDB y cadena verificadas con cobertura Cα completa | 304 |
| PDB con discrepancia de secuencia, isoforma o cobertura | 9 |

Se verificaron 155.394 correspondencias exactas entre posición FASTA y Cα. Los 31 PDB provisionales de `candidate_models/` provienen de `C:/GDrive2026/TM-MSA/AlphaFolds2/AlphaFold_PDB`. Los archivos `psyr_human.pdb` y `ogr1_human.pdb` se vincularon a `gpr65_human` y `gpr68_human` por DBREF, accesión y secuencia completa. Las demás altas se buscaron por identificador y se validaron contra la secuencia del manifiesto.

## Evidencia de casos prioritarios

| Receptor | Hallazgo | Decisión |
| --- | --- | --- |
| `cml2_human` | P46091, cadena A, 355/355 Cα. Secuencia GPCRdb idéntica al FASTA y a SEQRES. | Usar `cml2_human` en la revisión del manuscrito. |
| `npy6r_human` | Q99463, cadena A, 290/290 Cα. El PDB local declara una predicción AlphaFold y coincide con GPCRdb. GPCRdb lista modelos de estado y registra cero estructuras experimentales en la ficha consultada. | Corregir la descripción de sustituciones experimentales del manuscrito. |
| `mchr1_human` | Q99705. La ficha GPCRdb y SEQRES tienen 353 residuos e igualan los residuos 70–422 del FASTA histórico. | Resolver la isoforma de referencia antes de actualizar secuencia o derivados. |
| `agrv1_human` | Q8WXG9-4. El modelo contiene 1.466 Cα frente a 6.306 residuos del FASTA. El mapa diagnóstico identifica 1.460 coincidencias exactas y ningún Cα en la región TM histórica. | Mantener fuera de comparaciones estructurales hasta resolver la isoforma y la cobertura TM. |
| `celr1_human` | Q9NYQ6-2. El mapa diagnóstico identifica 1.394/3.014 Cα de la secuencia histórica y ningún Cα en la región TM histórica. | Revisar isoforma y modelo con coordenadas del dominio 7TM. |
| `agrg4_human` | Q8IZF6. Extracción local rotulada 7WUJ, cadena E de autor. RCSB identifica un constructo quimérico de ADGRG4 y GPCRdb confirma la cadena E. El artículo documenta el fragmento β activo unido a Gs. La extracción abarca 267/3.080 Cα en el mapa conservador y las 151 posiciones TM históricas. | Registrar estado activo del fragmento. Pendiente aceptar su uso frente a modelos de longitud completa. |
| `adrb1_human`, `npy4r_human`, `fshr_human`, `tshr_human` | Una diferencia puntual en cada secuencia del PDB. | Conciliar con la secuencia e isoforma autorizadas. |
| `oxer1_human` | El modelo coincide con los residuos 40–423 del FASTA histórico. | Confirmar la longitud de referencia antes de modificar datos. |

Las coordenadas locales pendientes son `aa3r_human` (P0DMS8), `celr2_human` (Q9HCU4) y `celr3_human` (Q9NYQ7). Para `aa3r_human`, RCSB documenta los candidatos experimentales 8X16 y 8X17 con agonista y proteína Gi. Las fichas GPCRdb de CELSR2 y CELSR3 ofrecen candidatos AlphaFold2-Multistate. La descarga directa desde la terminal falló en la resolución DNS durante esta sesión. Los tres receptores siguen en el manifiesto y su inclusión estructural depende de validar coordenadas, secuencia, cadena y estado.

Fuentes de los casos prioritarios. [GPCRdb CML2](https://gpcrdb.org/protein/cml2_human/) · [GPCRdb NPY6R](https://gpcrdb.org/protein/Q99463/) · [GPCRdb MCHR1](https://gpcrdb.org/protein/mchr1_human/) · [RCSB 7WUJ](https://www.rcsb.org/structure/7WUJ) · [GPCRdb 7WUJ](https://gpcrdb.org/structure/7WUJ) · [RCSB 8X16](https://www.rcsb.org/structure/8X16) · [RCSB 8X17](https://www.rcsb.org/structure/8X17) · [GPCRdb CELSR2](https://gpcrdb.org/structure/structure_models/receptor/celr2_human_active) · [GPCRdb CELSR3](https://gpcrdb.org/structure/structure_models/receptor/celr3_human_active).

## Estados de activación

El piloto ADRB2 (P07550) usa cuatro distancias Cα entre posiciones de TM3/TM7 y TM6. Las referencias del mismo receptor fueron 2RH1, cadena A inactiva, y 3SN6, cadena R activa. Se verificaron la cadena y la numeración con DBREF. La raíz del error cuadrático medio de los cuatro valores de distancia fue 0,438 Å frente a 2RH1 y 6,917 Å frente a 3SN6. El patrón favorece una conformación inactiva en este piloto. El manifiesto mantiene ADRB2 como indeterminado hasta validar un criterio con más referencias.

El manifiesto registra 1 estado experimental activo para una estructura parcial (7WUJ), 312 modelos presentes con estado indeterminado y 3 casos sin coordenadas. La tabla de modelos de GPCRdb de Fase 1 lista ambos estados para 311 identificadores del inventario tras el cruce de nombres disponible. Es un inventario de referencias candidatas. Cada par activo/inactivo debe verificarse con coordenadas, secuencia e isoforma idénticas, numeración, cobertura en posiciones comparables y una fecha o versión de descarga. Para evaluar sensibilidad por estado, las dos cohortes deben conservar los mismos receptores. [GPCRdb estructura de 2RH1](https://gpcrdb.org/structure/2RH1) · [PDB 2RH1](https://files.rcsb.org/download/2RH1.pdb) · [GPCRdb estructura de 3SN6](https://gpcrdb.org/structure/3SN6) · [PDB 3SN6](https://files.rcsb.org/view/3SN6.pdb).

## Método y reproducción

- El manifiesto de Fase 1 fija orden, longitud y hash de las secuencias. Se audita el primer modelo PDB y se selecciona la cadena con mayor respaldo de secuencia. Los empates quedan indeterminados. Se conservan identificador, número e inserción de cada residuo.
- Se acepta la numeración de SEQRES cuando los Cα la respetan y su secuencia coincide con el FASTA o es una subsecuencia contigua única. Para casos discrepantes, los bloques exactos únicos de al menos 12 residuos producen un mapa diagnóstico y un límite inferior de cobertura. Las posiciones sin correspondencia quedan explícitas.
- La cobertura TM usa las posiciones `M` de las topologías DeepTMHMM históricas cuya secuencia coincide con el FASTA. Los seis paneles nuevos quedan pendientes de anotación TM, y el contraste de topologías con GPCRdb corresponde a la Fase 3.
- Para seleccionar un modelo final, verificar primero identidad, cadena y cobertura TM. Entre candidatos compatibles, considerar estado, constructo, pares de residuos disponibles y calidad dentro del método de origen. Se registra pLDDT para predicciones AlphaFold y resolución para referencias experimentales verificadas. Los archivos PAE y de distancias se inventariaron, y se comprobó la numeración en 277 índices existentes.
- `derivatives_pending.csv` identifica los casos que requieren decidir o volver a calcular mapas, matrices y alineamientos si se acepta una entrada nueva. La regeneración experimental corresponde a la Fase 4.

Desde la raíz del repositorio, ejecutar con Python 3.10 o posterior.

```powershell
python -X utf8 scripts/audit_structures_phase2.py GPCRdb --output GPCRdb/audit/phase2 --donor-pdb GPCRdb/audit/phase2/candidate_models
```

`structural_manifest.csv` contiene una fila por receptor. `sequence_discrepancies.csv` registra los nueve casos con PDB y discrepancias. `priority_sequence_verification.csv` conserva los hashes y rangos del contraste con las fichas GPCRdb. `residue_map.csv.gz` incluye las correspondencias verificadas y su método. `adrb2_reference_ca.csv` conserva los anclajes consultados y `adrb2_state_pilot.csv` las distancias resultantes. `SHA256SUMS` cubre los archivos de la auditoría con LF normalizado para texto y bytes exactos para el mapa comprimido. `pdb_sha256` usa finales LF canónicos.
