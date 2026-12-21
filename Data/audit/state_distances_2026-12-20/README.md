# Regenerated matched-state structure inputs for Transept (20 December 2026)

This audit extends the source-labelled, geometry-screened 220-receptor cohort from [the activation-state audit](../activation_state_2026-12-20/README.md). It preserves all 316 primary sequences, the historical structures and their derivatives, and the prior 31-pair roots. Neither the model labels nor the descriptive geometry screen constitute independent confirmation of activation state. The 96 receptors outside the screened cohort remain in the primary resource.

## Validated outputs

| Check | Result |
| --- | ---: |
| Receptors / panels | 220 / 14 |
| Active-labelled / inactive-labelled models | 220 / 220 |
| Distance matrices / residue-index files | 440 / 440 |
| Matrix entries / residue indices | 180,933,216 / 228,432 |
| Matrix CSV size (uncompressed) | 1,443,956,152 bytes |
| Largest matrix CSV | 75,858,078 bytes |
| Transept-core verified numbered mappings | 440 / 440 |
| Identity and coverage of every verified mapping | 100% |
| Matrix maximum absolute rounding error | 0.00005 Å |

Each input has its exact chain-A Cα residues numbered 1 through the full receptor length (no imputation, trimming or generic-number substitution). A square matrix stores Euclidean distances between all full-length Cα coordinates, capped at 50 Å and serialized with four decimal places. Each corresponding index file stores one 1-based residue number per line. Both state conditions use identical FASTA sequences, original DeepTMHMM topology strings and canonical order within each panel. Every matrix was reread and checked for dimension, finite values, nonnegativity, range, symmetry, zero diagonal and coordinate agreement using an independent hypot-based distance calculation; indices and input hashes were also checked.

Transept-core commit `50ce3074a76941154fd268ef1f875d2ad65f6ff5` (develop-joel at execution), using its actual ThreeLineTopologyReader, StructureDataReader, PdbChainReader and StructureLoader with MappingPolicy.VERIFIED under Java 21.0.13.1, accepted all 440 models in 28 panel/state combinations with NUMBERED status, identity and coverage 1.0. The source files relevant to the loader and their dependencies were compiled directly with the JDK compiler module; this is a loader/mapping test, not a full Maven test or a Transept optimization run. For 50 unique PDB hashes already present in 75 records of the earlier structural inputs, both the regenerated matrix SHA-256 and index SHA-256 matched the existing record.

## Distribution and reproduction

The 440 matrices were actually generated and verified. To avoid adding about 1.44 GB of redundant CSV files to GitHub, the raw matrix files are **not committed**; their SHA-256, exact lengths, input SHA-256 and validation results are in `distance_manifest.csv`. All 440 actual index files and the 56 state-specific FASTA/topology files are distributed in `indices_and_sequence_inputs.tar.gz`; the archive's 496 members were independently read back and verified. The two state roots can be regenerated locally, including the full coordinate files. The 440 index files are also checked in uncompressed under [state_screened_transept/](../../../state_screened_transept/) (220 per state, 885,750 bytes total), with paths identical to the matrix siblings expected by Transept-core. The checked-in directory is an index-only distribution, not a complete executable input root. The archive is retained unchanged.

From the dataset repository root, with Python 3 (tested 3.12.16), NumPy (tested 2.3.5) and access to GPCRdb:

```bash
python Data/audit/activation_state_2026-12-20/materialize_states.py \
  --output ./state_screened_coordinates

python Data/audit/state_distances_2026-12-20/regenerate_state_distances.py \
  --data Data \
  --coordinates ./state_screened_coordinates \
  --output ./state_screened_transept_generated \
  --workers 4

python Data/audit/state_distances_2026-12-20/verify_regenerated.py \
  --root ./state_screened_transept_generated
```

Use new, separate directories; upstream coordinate changes fail SHA-256 checks. Do not pass the checked-in index directory as the generator output because the generator refuses a nonempty output root. After verification, run Transept with the generated active or inactive root, or merge the complete verified generated tree into the checked-in index tree for manual publication (e.g., `python -c "import shutil; shutil.copytree('state_screened_transept_generated', 'state_screened_transept', dirs_exist_ok=True)"`). A scoped Git attributes file preserves LF endings when the generated CSV, PDB and sequence inputs are checked out. Allow at least 2 GB of free space for the output plus the coordinate cache. Generated paths for both conditions are: `{state}/sequences/fasta/{panel}.fasta`, `{state}/sequences/tmregions/{panel}_predicted_topologies.3line`, `{state}/alphafold_pdb/{panel}/{id}.pdb`, `{state}/distances/{panel}/{id}_D.csv` and `{state}/distances/{panel}/{id}_idx.csv`. The validator uses the published hashes rather than trusting a freshly regenerated manifest.

The independent Java mapping test is provided as `VerifyStateInputs.java`. Build the pinned Transept-core commit with JDK 21 or compile the actual loader and its required classes, then compile this test against those classes or the packaged Transept-core JAR. Run it with the generated root and result CSV arguments (e.g., `java -Xmx5g -cp <classes-or-jar> VerifyStateInputs ./state_screened_transept_generated java_loader_validation.csv`, with the test class also on the classpath).

## Files

- `distance_manifest.csv` — one record per model, paths, inputs and outputs with SHA-256, sizes and validation.
- `panel_manifest.csv` — identical state membership/sequence/topology files and original-input checksums per panel.
- `java_loader_validation.csv`, `java_loader.log` — 440 exact mapping records and the execution log.
- `previous_derivative_comparison.csv` — 75 matches to prior records, 50 unique coordinate hashes.
- `indices_and_sequence_inputs.tar.gz` — actual compact archive of the generated indices and matched inputs.
- `regeneration.log`, `validation_summary.json`, `SHA256SUMS` — execution evidence and checksums.
- `regenerate_state_distances.py`, `verify_regenerated.py`, `VerifyStateInputs.java` — generator and independent validators.

**Remaining work.** The state-labelled coordinates remain predictions with a descriptive screen. The complete input roots pass the structural loader; regenerate alignment seeds/baselines and perform end-to-end scoring and optimization pilots for the 14 matched panels before the experimental campaign. No state-specific PAE arrays are supplied or inferred. No primary or historical files were overwritten, and no new release/DOI is assigned.
