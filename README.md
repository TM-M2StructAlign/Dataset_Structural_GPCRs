# Human GPCR Structural Alignment Benchmark Dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25472224.svg)](https://doi.org/10.5281/zenodo.25472224)

A curated benchmark of human G protein-coupled receptor (GPCR) sequences and structural inputs for evaluating multiple sequence alignment methods, with emphasis on transmembrane-aware and structure-guided alignment.

## Post-v2.0.0 working revision

State-specific seed alignments are being added incrementally. The [inventory](scripts/state_msa/inventory.csv) lists verified and pending combinations. See the [reproduction notes](scripts/state_msa/README.md) and [individual evaluations](scripts/state_msa/scores.csv). These additions are not part of the archived v2.0.0 release.

## Dataset scope

Version **2.0.0** contains **316 full-length human GPCR sequences across 15 panels**. Each primary panel uses its full receptor membership.

| Panel | Receptors |
|---|---:|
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

The benchmark is targeted, not an exhaustive census of all human GPCRs. Class A Orphan, olfactory O1/O2, vomeronasal V1 and unclassified groups are outside the current panel design. This does not imply that all orphan receptors are excluded: orphan receptors assigned to other included GPCR classes remain in their corresponding panels.

## Data layout

The `Data/` directory is the Transept data root. Dataset names are the stems used in the topology filenames.

| Path | Contents |
|---|---|
| `Data/sequences/fasta/` | Full-panel and state-specific FASTA sequence sets |
| `Data/sequences/tmregions/` | Three-line transmembrane topology files; required by Transept |
| `Data/alphafold_pdb/<dataset>/` | PDB coordinate files named `<protein_id>.pdb` |
| `Data/distances/<dataset>/` | Cα distance matrices (`<protein_id>_D.csv`) and residue indices (`<protein_id>_idx.csv`) |
| `Data/precomputed/<dataset>/` | Optional precomputed aligned FASTA seeds |
| `Data/GPCRdb_reference_alignments/` | GPCRdb source alignments and numbered reference views |
| `Data/alphafold_json/` | Available AlphaFold confidence/PAE records |
| `Data/weights/` | Auxiliary confidence-derived weights |

For a state-stratified dataset, the dataset name includes the suffix `_active` or `_inactive`. The same name must be used consistently across the topology filename, PDB directory, distance directory and precomputed directory. Sequence and topology inputs are kept directly in the functional `sequences/` directories.

### Transept naming convention

For a dataset named `Nucleotide_active`, Transept expects:

```text
Data/
├── sequences/tmregions/Nucleotide_active_predicted_topologies.3line
├── alphafold_pdb/Nucleotide_active/<protein_id>.pdb
├── distances/Nucleotide_active/<protein_id>_D.csv
├── distances/Nucleotide_active/<protein_id>_idx.csv
└── precomputed/Nucleotide_active/<tool>_Nucleotide_active.fasta
```

Run from the repository root, for example:

```bash
java -jar transept-core-<version>-jar-with-dependencies.jar run \
  --data-root Data --dataset Nucleotide_active \
  --seeds internal --output-root results --run-id smoke \
  --seed 1 --max-evaluations 200 --population-size 20
```

The topology file is the authoritative source of protein identifiers, sequences and order. Its third line must contain one topology character per amino acid. Each structural distance matrix must be square and symmetric, and its index file must contain one positive residue number per matrix row. PDB files are recommended so Transept can verify sequence-to-structure mapping. Missing or malformed structural inputs cause the affected protein to be reported without usable structure; sequence/topology errors or invalid seeds can stop a run.

## State-specific structural data

The 28 state-specific datasets cover 14 panels and 226 receptors with paired active- and inactive-labelled models. Each state uses its own coordinates, distance matrices and residue indices. The two states represent the same receptors and do not increase the total of 316.

The repository contains 452 state-specific PDB files, 452 distance matrices and 452 residue-index files. The geometry-screened subset comprises 220 receptor pairs (440 models). For this subset, exclude HCAR3 and SUCR1 (Alicarboxylic acid), P2RY2 and P2RY4 (Nucleotide), and GP132 and GPR68 (Proton) in both states. Model labels and geometric screening do not independently establish experimental activation states.

## References and citation

The full-sequence and numbered GPCRdb reference alignments are provided under `Data/GPCRdb_reference_alignments/`. The numbered TM1–TM7 views are intended for comparisons that require generic-numbered transmembrane positions. Reference alignments are not used as Transept optimization objectives.

### Zenodo release

- **Version 2.0.0** · Published 21 December 2026 · [Zenodo record](https://zenodo.org/records/25472224)
- **Version DOI** [10.5281/zenodo.25472224](https://doi.org/10.5281/zenodo.25472224)
- **Archive** [Dataset_Structural_GPCRs_v2.0.0.zip](https://zenodo.org/records/25472224/files/Dataset_Structural_GPCRs_v2.0.0.zip?download=1) (621.0 MB)
- **MD5** `189af7eacf07c15fca5fe3facc6f4ab0`
- **All versions** [10.5281/zenodo.23243973](https://doi.org/10.5281/zenodo.23243973)

### Recommended citation

Cedeño-Muñoz, J., Zambrano-Vega, C., & Nebro, A. J. (2026). *A Curated Dataset of Human GPCR Sequences, AlphaFold-Predicted Structures, Transmembrane Topologies, and Reference Alignments for Structural Bioinformatics* (Version 2.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25472224

**Methodological predecessor**

Cedeño-Muñoz, J., Zambrano-Vega, C., & Nebro, A. J. (2025). TMP-M2Align: A Topology-Aware Multiobjective Approach to the Multiple Sequence Alignment of Transmembrane Proteins. *Algorithms, 18*(10), 640. https://doi.org/10.3390/a18100640

## License

Version 2.0.0 is distributed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Upstream sequence, annotation and structure resources retain their own terms and attribution requirements. Users must comply with the applicable upstream conditions when reusing those records.
