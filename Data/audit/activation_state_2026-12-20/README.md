# Activation-state audit and screened coordinate cohort (20 December 2026)

**Scope:** all 316 benchmark sequences in their 15 original panels, without changing FASTA membership, topologies, historical coordinates or matrices. The state-conditioned files below are a separately recoverable coordinate resource, **not** a substitute for the existing complete Transept input roots. The state labels are GPCRdb predictions; geometric screening is not independent experimental confirmation.

## Evidence and results

The GPCRdb receptor-model catalogue and experimental-structure API were retrieved on 20 December 2026 (21 December UTC). Crosswalks use the GPCRdb IDs in the numbered residue map, not approximate protein names. Three historical identifiers map to different current identifiers: crfr1_human → crhr1_human, crfr2_human → crhr2_human and gp158_human → mglyr_human.

| Check | Receptors/models |
|---|---:|
| Sequence records (unchanged) | 316 |
| Catalogued models with both state labels | 311 receptors |
| Active only / inactive only / neither | 2 / 1 / 2 receptors |
| Full-model ZIPs successfully retrieved and parsed | 625 models |
| Exact whole-chain sequence, one Cα per position and all numbered TM1–TM7 sites | 607 models |
| Exact pairs passing that mapping check | 302 receptors |
| Pairs passing the descriptive geometry screen | 220 receptors (440 coordinates; 14 panels) |
| Pairs held for small/reversed geometry / missing descriptor sites | 47 / 11 receptors |
| Exact pairs held because class T2 lacks a class-specific screen in this audit | 24 receptors |
| Receptors without an exact predicted pair | 14 |

All 440 selected coordinate files and the 18 alternatives for the nine recoverable primary holds were recovered locally and matched their canonical PDB SHA-256. The model dates and methods are the catalogue annotations. ZIP and canonical PDB SHA-256 are both recorded (PDB line endings normalized to LF). Confidence is the mean carbonyl-C B-field value over sequence-matched numbered TM sites in the GPCRdb model format, used descriptively, not as a biochemical state measure. No PAE was inferred.

## Decision rule and scientific limits

For source-labelled active and inactive models, require identical benchmark receptor identity (SHA-256 of the full numbered chain A), one Cα per residue, all seven TM segments and all benchmark-mapped GPCRdb-numbered TM sites. For the descriptive geometry screen, require the active-minus-inactive Cα distance to be at least 0.5 Å for the GPCRdb TM6 descriptor (2x46–6x37 for A/B/C, 2x44–6x31 for F); Class A also requires the two prior diagnostics 3x50–6x34 and 3x50–6x30. Native compound numbering labels such as 2.46x46 are normalized to their structure-based x position within the same class; classes are not pooled. The 0.5 Å margin is a conservative descriptive choice, not a validated biological cutoff. T2 is held rather than extrapolating a Class A criterion despite its use of A-like numbers. The GPCRdb state definition uses a broader intracellular distance profile relative to experimental references. This audit does not reproduce that classifier or establish experimental state truth.

Compare active-labelled models **only with active-labelled models**, and inactive-labelled models **only with inactive-labelled models**, within the same panel and the same receptor roster. Use the intersection of numbered TM positions for pairwise comparisons and identical masks when contrasting states. The 220 pairs constitute an exploratory, source-labelled and geometry-screened cohort; structural comparisons requiring independently confirmed activation states remain pending. The other 96 receptors remain in the sequence benchmark and are excluded from this cohort. The installed 31-pair legacy roots and primary PDBs remain historical/candidate inputs rather than a certified uniform-state set. No cross-state comparison is a primary structural alignment benchmark; same-receptor contrasts are a separate sensitivity experiment.

## Eleven historical holds

The exact alternatives for ADRB1, NPY4R, FSHR, TSHR, OXER1, CELR1, CELR2, CELR3 and AGRG4 are recorded in structural_alternatives.csv, with the original archived ZIP paths and newly verified PDB hashes. All 18 alternative coordinate files pass whole-chain and numbered TM identity. Seven receptors pass the geometry screen; OXER1 and CELR3 remain on hold for geometry. MCHR1 has verified experimental constructs 8WWK/8YNS (222 of 228 shared numbered TM Cα, RMSD 2.4054 Å in the prior audit), a separate partially covered experimental control, not a full-length pair. AGRV1 remains a sequence/numbered-reference record: no human catalogue state pair and the historical primary isoform lacks mapped TM Cα. Neither MCHR1 nor AGRV1 is in the predicted matched cohort. No artificial coordinates or sequence edits were made. These alternatives resolve availability/identity in a separate coordinate resource; replacing primary files and regenerating their distance matrices and indices remain pending.

The five receptors without both catalogue states are MCHR1, AGRV1 (neither), RXFP1, AGRF5 (active only), GP179 (inactive only). Experimental catalogue IDs are discovery evidence, not automatically accepted coordinate maps. Nine additional receptors have both predicted models but at least one fails sequence correspondence (see receptor_state_decisions.csv).

## Files and reproduction

- catalog_availability.csv: 316 catalogue rows including the current ID and model download URLs.
- model_validation.csv: 625 actual PDB validation rows, including hashes, sequence and numbered TM coverage, geometry descriptors, method and date.
- receptor_state_decisions.csv: all 316 eligibility decisions; experimental catalogue hits are unvalidated unless explicitly documented.
- state_matched_candidates.csv: 440 rows with identical 220-receptor membership in each of the two state conditions.
- eleven_structural_holds.csv and structural_alternatives.csv: individual decisions, 18 recoverable alternatives and paths to previously archived models.
- catalog.html.gz and structures.json.gz: compressed source snapshots. Source URLs: https://gpcrdb.org/structure/homology_models/ and https://gpcrdb.org/services/structure/ respectively.
- audit_pairs.py, make_state_cohorts.py and materialize_states.py: reproducible audit, eligibility and recovery.

To rerun the audit, create a scratch directory, decompress the snapshots there as catalog.html and structures.json, copy Data/sequences/manifest.csv, Data/audit/phase3/numbered_residue_map.csv and Data/audit/phase5/structure_holds.csv there, then run `python audit_pairs.py SCRATCH_DIR` (requires lxml and Internet) and `python make_state_cohorts.py SCRATCH_DIR`. For stable hashes, use the source snapshots from this audit; a changed upstream PDB will fail checksum validation on recovery.

To recover the selected 440 files (full receptor PDBs; Internet required):

```bash
python Data/audit/activation_state_2026-12-20/materialize_states.py --output ./state_screened_coordinates
```

The output contains active/alphafold_pdb/PANEL/RECEPTOR.pdb and inactive/alphafold_pdb/PANEL/RECEPTOR.pdb. Use --only with one or several receptor IDs for a pilot, or --manifest pointing at structural_alternatives.csv to recover the 18 alternatives (including the four coordinates with unresolved geometry). The recovery script verifies canonical PDB hashes and refuses to overwrite differing files. The 440 distance matrices and residue-index files have now been generated and validated with the actual Transept-core loader; see the [matched-state structural-input regeneration](../state_distances_2026-12-20/README.md) for the scripts, hashes and archive of indices and matched sequence/topology inputs. The recovered coordinate-only directory must be passed through that generator to create the complete loader-validated structural roots. Controls/baselines and end-to-end scoring remain pending. The previously archived coordinate ZIPs are not duplicated. No new release or DOI is assigned.

Sources: [GPCRdb structure model catalogue](https://gpcrdb.org/structure/homology_models/); [GPCRdb structure descriptors](https://docs.gpcrdb.org/structures.html); [GPCRdb 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11701689/) (see database publication); [MCHR1 8WWK](https://www.rcsb.org/structure/8WWK) and [8YNS](https://www.rcsb.org/structure/8YNS).
