# Named matched-state panels for Transept-core

The 15 original panels (316 unique receptors) are unchanged, including their sequence manifest, references and historical data. The 14 geometry-screened source-labelled pairs of panels are represented as 28 additional named datasets (220 matched receptors per condition; 440 model entries, not 440 unique receptors). The Class T2 panel is not duplicated. These are exploratory predicted states, not experimentally validated activation classifications.

## Exact CLI layout

Use `--data-root Data --dataset classA_001_active` or `--dataset classA_001_inactive`. The active and inactive suffix applies to the *dataset* name, not the protein identifier:

- `Data/sequences/fasta/classA_001_active.fasta`
- `Data/sequences/tmregions/classA_001_active_predicted_topologies.3line`
- `Data/sequences/gff3/classA_001_active.gff3`
- `Data/alphafold_pdb/classA_001_active/{id}.pdb`
- `Data/distances/classA_001_active/{id}_D.csv` and `{id}_idx.csv`
- `Data/GPCRdb_reference_alignments/classA_001_active.fasta`; numbered views and column maps use the same dataset name in `tm1_tm7/` and `tm1_tm7_h8/`. Transept's explicit `score --reference` option can point to the full reference; use the numbered masks for the independently validated correspondence assessment, not a truncated reference as full-length input.
- `Data/precomputed/classA_001_active/{method}_classA_001_active.fasta` (see seed distinctions below).

FASTA, three-line topology, derived GFF3, references and indices are identical across states for each paired panel. Coordinates and distance matrices are state-specific; GFF3 is a new serialization of the existing exact topology strings, not a new prediction. Full and numbered references are restricted to exact matched membership, with all-gap columns removed and numbered column maps kept in step. Source positions are inherited from the original panel in `GPCRdb_reference_alignments/numbered_residue_map.csv` (use `original_panel` in `named_reference_views.csv` and the generic number in each new column map).

## Git distribution and local completion

All 440 indices, 28 FASTA, 28 three-line files, 28 GFF3 files, 28 full references, 56 numbered FASTA views and 56 numbered column maps are checked in. The original repository already contains exact Git blobs for 56 of the 440 PDB and matrix pairs; those 56 pairs are checked in at the new names without changing a byte. The remaining 384 PDB and 384 matrix files were generated/verified locally but are not committed through the available connector. The per-model manifest explicitly records availability. The previously checked-in index-only root is removed; the archived inputs in the original audit remain unchanged. The repository is **not a complete 28-dataset executable distribution until the remaining large files are installed**.

From the repository root, with Python 3.12 and NumPy 2.3.5:

```bash
python -m pip install numpy==2.3.5
python Data/audit/activation_state_2026-12-20/materialize_states.py --output state_screened_coordinates
python Data/audit/state_distances_2026-12-20/regenerate_state_distances.py --data Data --coordinates state_screened_coordinates --output state_screened_transept_generated --workers 4
python Data/audit/state_distances_2026-12-20/verify_regenerated.py --root state_screened_transept_generated
python Data/audit/state_named_2026-12-20/install_named_states.py --data Data --generated state_screened_transept_generated
python Data/audit/state_named_2026-12-20/verify_named_states.py --data Data
```

The installer verifies every input and refuses to overwrite differing present files. It only installs the 28 suffixed datasets, never modifies the original 15. Allow at least 4 GB free disk for coordinates, generation and installation. For a fresh checkout use the verifier with `--published-only` to check the distributed subset; omit the option after installation. Run the actual Transept-core optimization/scoring only after the complete verifier passes and the required seeds are ready.

## Non-PDB precomputed seeds

For three panels (Melatonin, Steroid, classF), membership and source FASTA/topology hashes are unchanged; 16 historical alignment files (eight originals copied twice) are reusable with their method names. For 11 changed panels, 92 aligned FASTA files (46 original alignments restricted to the matched membership, copied twice) are named `projected_{method}_{dataset}.fasta`. They retain only selected receptors, ungapped sequences verified, with all-gap columns removed. These are **projected initialization seeds, not reruns or valid independent baselines of the original methods**. If used for initialization, explicitly select e.g. `--seeds projected_mafft`. All changed-membership sequence/topology baselines still need fresh reruns with the actual tools to obtain comparable baseline scores; methods absent from the original (88 method/dataset combinations) are declared unavailable. No precomputed structure-dependent alignments were copied or computed per the author's instruction. No scientific claim is made from projected seeds.

## Traceability

- `named_panel_manifest.csv`: 28 named state datasets and availability counts.
- `named_structure_manifest.csv`: 440 entries; hashes, canonical renamed paths and availability.
- `named_metadata_manifest.csv`: references, GFF3 and sequence/topology precomputed seeds, source paths, status and hashes.
- `named_reference_views.csv`, `named_topology_sources.csv`: state-named reference/annotation provenance.
- `sequence_seed_manifest.csv`: exact reuse vs projected seeds vs unavailable originals.
- `prepare_named_metadata.py`, `install_named_states.py`, `verify_named_states.py`: deterministic tools.
- `validation.log`: local verification with all 440 structural triples present.

The original 440 state-specific coordinate/matrix/index triples were validated with Transept-core develop-joel commit `50ce3074a76941154fd268ef1f875d2ad65f6ff5`; here the exact bytes were rechecked at the renamed destinations. This is a path/hash validation, not a new full end-to-end Transept experiment. The remaining structure-based alignments and scientific activation-state validation are deferred.
