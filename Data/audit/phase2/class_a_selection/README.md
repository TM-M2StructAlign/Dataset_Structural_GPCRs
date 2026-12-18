# Fase 2. Selección de modelos de las 32 altas de Class A

Se archivaron 64 modelos del catálogo de GPCRdb, con una predicción etiquetada activa y otra inactiva por receptor. Todos constan en el catálogo con fecha de modelo 2024-05-15. El archivo original, su fecha de adquisición UTC y su SHA-256 figuran en [source_snapshots.csv](source_snapshots.csv). Las filas individuales incluyen el método, la URL y el hash del PDB con finales de línea LF.

La selección requiere que la cadena A reproduzca el FASTA completo en identidad y numeración de los Cα, y que cada posición numerada de TM1 a TM7 esté representada por el aminoácido esperado. El pLDDT se resume sobre esas posiciones a partir del factor B del átomo carbonilo C. En los PDB de GPCRdb, el campo de Cα puede almacenar la numeración genérica.

[model_selection.csv](model_selection.csv) contiene los 64 modelos de GPCRdb y un control de AlphaFold DB. Se seleccionaron 31 pares, con 43 predicciones AlphaFold2-Multistate y 19 AlphaFold2. En ambos PDB de GPCRdb de *OPSR*, las coordenadas corresponden a leucina en 153 y serina en 180, frente a metionina y alanina en el FASTA. El control de AlphaFold DB P04000 coincide en los 364 residuos y conserva el estado indeterminado.

## Control geométrico

[paired_state_diagnostics.csv](paired_state_diagnostics.csv) registra las distancias Cα de 3x50 a 6x34 y a 6x30 en cada predicción con numeración genérica GPCRdb. Se describe la resta activo menos inactivo. Un umbral descriptivo de 0,5 Å identifica separaciones pequeñas para revisar.

- En 25 pares, ambas distancias son al menos 0,5 Å mayores en el modelo activo.
- En `gp132_human` y `p2ry2_human`, ambas son más de 0,5 Å menores en el modelo activo.
- `hcar3_human`, `gpr68_human`, `p2ry4_human` y `sucr1_human` muestran diferencias pequeñas o mixtas.

Se conservan las etiquetas de predicción de GPCRdb. La geometría de dos distancias es un filtro de revisión. La aceptación científica de los estados requiere comprobaciones adicionales, especialmente para esos seis receptores y cuando el método difiere entre estados.

Fuentes. [Modelos y estados de GPCRdb](https://gpcrdb.org/structure/homology_models/) · [AlphaFold DB P04000](https://alphafold.ebi.ac.uk/entry/P04000).

