# GPCRdb Structural Alignment Benchmark Dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23243974.svg)](https://doi.org/10.5281/zenodo.23243974)

This repository provides a comprehensive benchmark dataset for the evaluation of **multiple sequence alignment (MSA) methods**, with a particular emphasis on **structure-aware and transmembrane-aware alignment of G protein-coupled receptors (GPCRs)**.

The dataset integrates **sequence data, AlphaFold2-predicted structures, distance matrices, transmembrane region annotations, reference alignments**, and **processed alignment results** obtained from multiple software tools.

It is designed to support **reproducible research** in structural bioinformatics, topology-aware alignment, and multi-objective optimization of MSAs.

**Dataset Overview:**
- **Phase 1 candidate:** 316 human GPCR sequences across 15 panels
- **Coverage:** Nine historical panels and six additional Class A panels
- **Sequence source:** GPCRdb, with UniProt-linked identifiers used for structure retrieval
- **Structure data:** AlphaFold Protein Structure Database coordinate models (PDB) and Predicted Aligned Error records (JSON)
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

The local candidate contains 316 human receptor sequences in 15 panels. The nine historical panels retain their membership, identifiers, order, and sequences. The six added Class A panels are provisional until their GPCRdb classification, UniProt identity, and experimental inputs have been verified.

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

[The panel inventory](GPCRdb/sequences/panel_inventory.csv) records counts and FASTA hashes. [The sequence manifest](GPCRdb/sequences/manifest.csv) records the ordered receptors and sequence hashes. [The Phase 1 audit](GPCRdb/audit/phase1/README.md) documents source snapshots, unresolved groups and reproducibility. The seven reduced panels and their original artifacts are available in the archived release.

---

## Directory structure

| Path | Contents |
| --- | --- |
| `GPCRdb/sequences/` | Panel FASTA, active inventory and receptor manifest, historical CSV, GFF3 and topology files |
| `GPCRdb/alphafold_pdb/` and `GPCRdb/alphafold_json/` | Existing structures and PAE records |
| `GPCRdb/distances/` and `GPCRdb/weights/` | Existing residue distances and confidence weights |
| `GPCRdb/reference_alignments/` | Existing GPCRdb-derived alignments |
| `GPCRdb/precomputed/` | Existing full-panel baselines and alignment files |
| `GPCRdb/audit/phase1/` | Input snapshots, audit records, checksums and archive inventory |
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
- **AlphaFold Protein Structure Database records:**
  - **PDB format** (`alphafold_pdb/`): Predicted coordinate models used for structural analysis
  - **JSON format** (`alphafold_json/`): Predicted Aligned Error (PAE) records associated with the retrieved models

### Derived Data
- **Distance Matrices** (`distances/`): Pairwise Cα distance matrices computed from the predicted structures
- **Weights** (`weights/`): Auxiliary PAE-derived confidence-weight matrices retained for reproducible confidence-aware analyses and alternative scoring workflows. These matrices are not consumed by the current TM-M2StructAlign structural objective.

### Reference Alignments (`reference_alignments/`)
The existing GPCRdb-derived reference alignments correspond to historical full panels. Reference coverage and generic-number annotations will be audited during the revision.

---

## Software evaluation results

`GPCRdb/precomputed/baselines.csv` indexes existing alignment outputs for the nine historical full panels. `Tests/` holds historical runs, including reduced-panel results for reproducibility. Use the sequence inventory to determine current panel membership.

The six added panels currently contain sequence data. Structure selection, topology and reference alignment validation are required before experimental use.

---

## Usage

Use `GPCRdb/sequences/fasta/` for candidate sequences. For the archived workflows and their experimental inputs, use the exact v1.0.0 snapshot. Phase 1 prepares membership for the revised benchmark. Experimental evaluation with Transept requires the structural and reference audits and a frozen release.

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

The **compiled and derived dataset** is released under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** license, as indicated in the Zenodo record.

Upstream sequence, annotation, and structure resources retain their respective licenses, terms of use, and attribution requirements. Users reusing GPCRdb, UniProt-linked, or AlphaFold Protein Structure Database records should also comply with the conditions of the corresponding upstream resource.

---

## Changelog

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
