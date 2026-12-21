# Human GPCR Structural Alignment Benchmark Dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23243974.svg)](https://doi.org/10.5281/zenodo.23243974)

This repository provides a targeted benchmark dataset for the evaluation of **multiple sequence alignment (MSA) methods**, with a particular emphasis on **structure-aware and transmembrane-aware alignment of G protein-coupled receptors (GPCRs)**.

The dataset integrates **sequence data, AlphaFold2-predicted structures, distance matrices, transmembrane region annotations, reference alignments**, and **processed alignment results** obtained from multiple software tools.

It is designed to support **reproducible research** in structural bioinformatics, topology-aware alignment, and multi-objective optimization of MSAs.

**Dataset Overview:**
- **Revision candidate:** 316 human GPCR sequences across 15 panels
- **Coverage:** Nine historical panels and six additional Class A panels
- **Sequence source:** GPCRdb, with UniProt-linked identifiers used for structure retrieval
- **Structure data:** Predicted coordinates from AlphaFold DB and GPCRdb, with PAE records where available
- **Alignment tools evaluated:** sequence-based baselines plus major structure-based tools
- **New additions:** dedicated experiment outputs and workflow scripts for Mustang, Caretta, mTM-align, FoldMason, and US-align

---

## Archived dataset release

The dataset version described in the companion *Data in Brief* article is permanently archived in Zenodo.

- **Version:** 1.0.0
- **Version DOI:** [10.5281/zenodo.23243974](https://doi.org/10.5281/zenodo.23243974)
- **DOI for all versions:** [10.5281/zenodo.23243973](https://doi.org/10.5281/zenodo.23243973)
- **GitHub release:** [v1.0.0](https://github.com/TM-M2StructAlign/Dataset_Structural_GPCRs/releases/tag/v1.0.0)
- **Source snapshot:** Git commit `75287f1da907248aa29b8fb5adf17a4c63891797`

For reproducible use of the dataset described in the associated publication, please cite the version-specific Zenodo DOI above. The GitHub repository is the active development location and may receive documentation or future data updates after this archived release.

---

## Project ecosystem

This benchmark is part of the TM-M2StructAlign research ecosystem:

| Resource | Repository |
| --- | --- |
| **TM-M2StructAlign source code** | [TM-M2StructAlign](https://github.com/TM-M2StructAlign/TM-M2StructAlign) |
| **GPCR structural benchmark and experimental resources** | [Dataset_Structural_GPCRs](https://github.com/TM-M2StructAlign/Dataset_Structural_GPCRs) |
| **Main manuscript and supplementary material** | [TM-M2StructAlign-Paper](https://github.com/JOELITO07/TM-M2StructAlign-Paper) |

The companion data-article manuscript is maintained in [TM-M2StructAlign_Dataset_paper](https://github.com/JOELITO07/TM-M2StructAlign_Dataset_paper).

---

## Phase 1 sequence inventory

The local candidate contains 316 human receptor sequences in 15 panels. The nine historical panels retain their membership, identifiers, order, and sequences. The six added Class A panels have runnable Transept inputs, with the model-state and topology qualifications described below.

| Panel | Receptors |
| --- | ---: |
| Class A · Aminergic | 36 |
| Class A · Peptide | 76 |
| Class A · Protein | 30 |
| Class A · Lipid | 36 |
| Class B1 · Secretin | 15 |
| Class B2 · Adhesion | 33 |
| Class C · Glutamate | 22 |
| Class F · Frizzled | 11 |
| Class T2 · Taste 2 | 25 |
| Melatonin | 2 |
| Nucleotide | 12 |
| Steroid | 2 |
| Alicarboxylic acid | 5 |
| Retinal | 7 |
| Proton | 4 |
| **Total** | **316** |

[The panel inventory](Data/sequences/panel_inventory.csv) records counts and FASTA hashes. [The sequence manifest](Data/sequences/manifest.csv) records the ordered receptors and sequence hashes. [The Phase 1 audit](Data/audit/phase1/README.md) documents source snapshots, unresolved groups and reproducibility. The seven reduced panels and their original artifacts are available in the archived release.

---

## Inclusion and exclusion criteria

The candidate is a **targeted benchmark**, not an exhaustive census of human GPCRs. Its purpose is to support reproducible sequence-, topology- and structure-aware alignment comparisons within the selected biological panels.

**Inclusion.** Human receptor sequences belonging to the nine historical panels or six selected additional Class A groups (Melatonin, Nucleotide, Steroid, Alicarboxylic acid, Retinal and Proton). The 284 historical sequences and 32 additions form 15 panels (316 unique receptor identifiers). Membership is defined by the [active sequence manifest](Data/sequences/manifest.csv), and no artificial 19-receptor subsets are used in the active benchmark. Eligibility for analyses that require structural coordinates, matched activation states or numbered reference positions is assessed separately using the corresponding metadata.

**Exclusion.** The following groups are outside the scope of the current panel design:

| GPCRdb group | Rationale |
| --- | --- |
| Class A Orphan | Integration requires an individual assessment of receptor classification and grouping by sequence homology rather than treating this heterogeneous category as a single alignment panel. |
| O1 and O2 (olfactory) | Distinct receptor classes outside the Class A expansion; dedicated olfactory panels would need to be defined. |
| V1 (vomeronasal) | Outside the selected panel design. |
| Unclassified | Classification requires clarification before assignment to biologically defined panels. |

These are scope decisions, not claims that the excluded receptors lack sequences, structural models or biological relevance. Orphan status is not a general exclusion criterion: seven receptors assigned to Class C Orphan in the archived GPCRdb model inventory are retained in Class C. The exclusion of Class A Orphan must therefore not be interpreted as exclusion of all orphan GPCRs.

For transparency, the [GPCRdb model inventory collected on 18 December 2026](Data/audit/phase1/models.tsv), cross-checked by unique receptor identifier against the active sequence manifest, contains 76 Class A Orphan, 57 O1, 350 O2 and five unclassified entries not represented in the active panels. The seven Class C Orphan identifiers are represented. These counts describe the archived model inventory, not a complete or current human GPCR census; V1 is outside that inventory and is not quantified here. Results on these 15 panels should not be generalized to the excluded groups without further validation.

---

## Directory structure

| Path | Contents |
| --- | --- |
| `Data/sequences/` | Panel FASTA, active inventory and receptor manifest, historical CSV, GFF3 and topology files |
| `Data/alphafold_pdb/` and `Data/alphafold_json/` | Coordinate models and available PAE records |
| `Data/distances/` and `Data/weights/` | Cα distances, residue indices and available confidence weights |
| `Data/GPCRdb_reference_alignments/` | Full-sequence source alignments (15 panels; one partial row) and numbered GPCRdb reference views |
| `Data/precomputed/` | Historical full-panel alignments and sequence-only controls for the six additions |
| `Data/conditions/active/` and `Data/conditions/inactive/` | Transept data roots for the matched prediction sets of the six added panels |
| `Data/audit/phase1/` | Input snapshots, audit records, checksums and archive inventory |
| `Tests/` | Historical execution outputs and reports from v1.0.0 |
| `scripts/` | Data utilities and historical alignment workflows |

---

## Data Components and Usage

### Sequences (`sequences/`)
- **FASTA files:** High-quality protein sequences in FASTA format
- **Active inventory:** Panel summary in `panel_inventory.csv` and ordered receptor records in `manifest.csv`. The archived summary describes the nine historical panels.
- **GFF3 annotations:** Gene feature format annotations
- **Transmembrane regions:** Pre-identified and annotated TM regions for each protein

### Structural Data
- **PDB format** (`alphafold_pdb/`): Predicted coordinate models used for structural analysis
- **JSON format** (`alphafold_json/`): Available Predicted Aligned Error (PAE) records associated with the retrieved models. The new GPCRdb PDB export did not contain PAE.

### Derived Data
- **Distance Matrices** (`distances/`): Pairwise Cα distance matrices computed from the predicted structures
- **Weights** (`weights/`): Auxiliary PAE-derived confidence-weight matrices retained for reproducible confidence-aware analyses and alternative scoring workflows. These matrices are not consumed by the current TM-M2StructAlign structural objective.

### Reference Alignments (`GPCRdb_reference_alignments/`)
The full-sequence source FASTA alignments at this directory level cover all 15 panels: nine historical references and six new alignments retrieved from the GPCRdb REST service on 21 December 2026 (UTC). All 32 added receptor rows and 315 of 316 rows overall recover the exact benchmark amino-acid sequence when gaps are removed. The historical Class B2 alignment contains one partial row (`agrv1_human`, Q8WXG9): the current GPCRdb protein record has all 6,306 benchmark residues, whereas both the old and fresh GPCRdb alignment return exactly residues 1,246–6,306 (5,061 residues). The missing 1,245 N-terminal residues have no generic numbers. The partial row is retained for provenance but excluded from evaluation requiring exact full-sequence reference recovery; its numbered reference mapping is retained. No missing correspondences are imputed.

The `tm1_tm7/` and `tm1_tm7_h8/` views and their column maps cover all 15 panels and all 316 receptors. `numbered_residue_map.csv` maps reference positions to the complete FASTA sequences. Use these numbered views for primary, masked structural-reference evaluation; full-sequence source alignments are supplementary descriptive references and are not a structural gold standard in unnumbered regions. See the [full-length acquisition and validation audit](Data/audit/phase3/full_length_2026-12-21/README.md) for source snapshots, checksums, coverage and reproducible validation.

---

## Software evaluation results

`Data/precomputed/baselines.csv` indexes existing alignment outputs for the nine historical full panels. `Tests/` holds historical runs, including reduced-panel results for reproducibility. Use the sequence inventory to determine current panel membership.

The [RMSD and quality-control audit](Data/audit/phase5/README.md) documents the archived Caretta and mTM-align outputs and the current RMSD diagnostic using GPCRdb-numbered TM1–TM7 positions. It reports the paired Cα count and coverage for each comparison.

The six added panels have de novo sequence-only controls generated by center-star alignment. Those controls support loading and scoring checks. The protocol's sequence and structure baselines remain to be generated.

---

## Usage

Use `Data` as Transept's `--data-root` and select a panel by its FASTA filename stem, for example `--dataset Nucleotide`. The main root contains full FASTA and topology records, PDBs, matrices and residue indices for the 32 added receptors. It uses 31 models labelled inactive by GPCRdb as the default structural input. Retinal includes an exact-sequence AlphaFold DB model for `opsr_human` with unassigned state. All 32 added receptors, including OPSB and OPSR, now use sequence-matched DeepTMHMM annotations in the 3-line topology format. [Topology sources](Data/sequences/tmregions/topology_sources.csv) · [Structural inputs and SHA-256 hashes](Data/structural_inputs.csv).

The installed roots `Data/conditions/active` and `Data/conditions/inactive` preserve the original 31 source-labelled candidate pairs and identical sequence, topology and control membership. They are not uniformly validated state sets. Retinal contains six paired entries per root. The [activation-state audit](Data/audit/activation_state_2026-12-20/README.md) extends the screening to all 316 receptors: 625 retrieved models, 607 exact sequence/TM matches, 302 exact predicted pairs, and 220 pairs (440 coordinates across 14 panels) passing a conservative descriptive geometry screen. The [matched coordinate manifest](Data/audit/activation_state_2026-12-20/state_matched_candidates.csv) and [recovery script](Data/audit/activation_state_2026-12-20/materialize_states.py) define identical receptor membership per state. Compare active-labelled with active-labelled and inactive-labelled with inactive-labelled within each panel; use common numbered TM masks. The 96 held receptors remain in the sequence benchmark. The source labels and limited geometry descriptors do not certify biological activation state. All 440 full-length C-alpha distance matrices and 440 residue-index files have been generated and verified, with 440/440 exact NUMBERED mappings in the actual Transept-core loader. The [matched-state structural-input regeneration](Data/audit/state_distances_2026-12-20/README.md) distributes actual indices and matched FASTA/topologies plus scripts and SHA-256 manifests for reproducing the approximately 1.44 GB of matrix CSVs on demand, in separate active/inactive roots. The 440 uncompressed residue-index CSVs (885,750 bytes) now reside inside the original Data layout, under `Data/distances/{panel}_active/` and `Data/distances/{panel}_inactive/`. The [named state datasets](Data/audit/state_named_2026-12-20/README.md) add 28 identifiers (14 matched panels × two states) alongside the unchanged 15 original datasets. All state FASTA, topology, GFF3 and reference files, and 56 byte-identical previously available PDB/matrix pairs, are checked in. The remaining 384 PDB and 384 matrix files are locally reproducible/verified; install them under the same Data root using the named-state installer. Nonstructural seeds are exact copies only for unchanged membership; restricted alignments have a projected_ prefix and are not rerun baselines. Structure-dependent precomputed alignments remain deferred. Alignment seeds/baselines and end-to-end scoring remain pending before the state-stratified benchmark. [Structural selection](Data/audit/phase2/class_a_selection/README.md) · [Transept loading and scoring checks](Data/audit/phase4/installed_class_a/README.md).

The revised tree uses `Data/` for the benchmark and `Data/GPCRdb_reference_alignments/` for reference alignments. It is the local candidate for the proposed v2.0.0 release. See the [migration notes and verification procedure](Data/audit/phase6/README.md). Use the exact v1.0.0 snapshot for archived workflows and their experimental inputs.

---

## Citation

If you use this dataset or the associated software, please cite the relevant methodological publications and data resource.

**Dataset (recommended citation for version 1.0.0)**

Zambrano-Vega, C., Cedeño-Muñoz, J., & Nebro, A. J. (2026). *A Curated Dataset of Human GPCR Sequences, AlphaFold-Predicted Structures, Transmembrane Topologies, and Reference Alignments for Structural Bioinformatics* (Version 1.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.23243974

**Published predecessor**

Cedeño-Muñoz, J., Zambrano-Vega, C., and Nebro, A. J. (2025). *TMP-M2Align: A Topology-Aware Multiobjective Approach to the Multiple Sequence Alignment of Transmembrane Proteins*. **Algorithms, 18**(10), 640. https://doi.org/10.3390/a18100640

**Current structure-guided method**

Cedeño-Muñoz, J., Zambrano-Vega, C., and Nebro, A. J. *TM-M2StructAlign: A Multiobjective Tool for Structure-Guided Multiple Sequence Alignment of G Protein-Coupled Receptors Using AlphaFold2-Derived Constraints*. Manuscript prepared for **Computational Biology and Chemistry**. Manuscript source: [TM-M2StructAlign-Paper](https://github.com/JOELITO07/TM-M2StructAlign-Paper).

**Companion data article**

*A Curated Dataset of Human GPCR Sequences, AlphaFold-Predicted Structures, Transmembrane Topologies, and Reference Alignments for Structural Bioinformatics*. Data-article manuscript source: [TM-M2StructAlign_Dataset_paper](https://github.com/JOELITO07/TM-M2StructAlign_Dataset_paper). Archived dataset: [Zenodo v1.0.0](https://doi.org/10.5281/zenodo.23243974).

---

## License and Terms of Use

The **archived v1.0.0 dataset** was released under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** license, as indicated in its Zenodo record.

Upstream sequence, annotation, and structure resources retain their respective licenses, terms of use, and attribution requirements. Users reusing GPCRdb, UniProt-linked, or AlphaFold Protein Structure Database records should also comply with the conditions of the corresponding upstream resource.

---

## Changelog

### Proposed v2.0.0 (local candidate)

- Renamed the active data root and GPCRdb reference directory.
- Installed the six validated Class A inputs and paired state datasets, numbered reference views and quality-control audits.
- Made the baseline index and structure-aligner lists portable across checkouts.

### Phase 1 (local candidate)
- Added 32 provisional Class A sequences and verified membership of the 15-panel candidate.
- Retired the reduced panels from the active data tree and baseline index.

### v1.0.0 (Zenodo archival release)
- Archived the dataset in Zenodo: https://doi.org/10.5281/zenodo.23243974
- 284 human GPCR sequences across nine classes/subclasses
- Seven deterministic 19-protein subsets (133 sequence instances)
- AlphaFold Protein Structure Database coordinate models and PAE records
- Cα distance matrices, residue-index maps, and auxiliary PAE-derived confidence-weight matrices
- GPCRdb-derived reference alignments
- Precomputed outputs and execution artifacts for sequence- and structure-based aligners
- Workflow and utility scripts for reproducible data preparation and structural-alignment experiments
- Exact archived source snapshot: commit `75287f1da907248aa29b8fb5adf17a4c63891797`


### Precomputed alignments for the six additional original Class A panels

The [new alignment-generation audit](Data/audit/class_a_precomputed_2026-12-20/README.md) records 60/66 verified new MSAs using locally executed programs for the six added original panels (32 receptors). The historical control alignments are preserved. All accepted FASTA recover the exact input sequences; the six TM-Aligner combinations remain unexecuted due to no local runnable distribution. All ten locally available methods succeeded in the six panels. No historical objective scores or state-specific alignments are changed.
