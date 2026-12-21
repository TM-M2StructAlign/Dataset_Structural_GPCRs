# Human GPCR Structural Alignment Benchmark Dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23243974.svg)](https://doi.org/10.5281/zenodo.23243974)

A curated benchmark of human G protein-coupled receptor (GPCR) sequences and structural inputs for evaluating multiple sequence alignment methods, with emphasis on transmembrane-aware and structure-guided alignment.

## Dataset scope

The current development dataset contains **316 human GPCR sequences across 15 panels**: nine historical panels and six additional Class A panels. The active panel inventory does not use the former artificial 19-receptor subsets.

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

For a state-stratified dataset, the dataset name includes the suffix `_active` or `_inactive`. The same name must be used consistently across the topology filename, PDB directory, distance directory and precomputed directory. Sequence and topology inputs are kept in the functional `sequences/` directories; no parallel `conditions/` tree is required.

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

## State-specific data readiness

The six additional Class A panels have matched active/inactive input sets. During the consolidation of the former `Data/conditions/` tree, missing PDBs, distance matrices, residue indices and sequence-only control alignments were installed into their Transept-standard locations. FASTA and topology files were reconciled by receptor identifier and exact sequence/topology-length checks. The active and inactive sequence/topology inputs are identical where the biological sequence set is the same; the structural coordinates and their derived distances remain state-specific.

**Important — structural readiness is partial across the 28 state-specific datasets.** The 12 state datasets for the six additional panels (Alicarboxylic acid, Melatonin, Nucleotide, Proton, Retinal and Steroid; active and inactive) have matching topology, FASTA, PDB, distance matrix and residue-index files for every receptor. The other 16 state datasets — `classA_001`, `classA_002`, `classA_003`, `classA_004`, `classB1`, `classB2`, `classC` and `classF`, each active and inactive — still contain missing PDBs and/or distance matrices for receptors listed in their topology files. They must not be treated as structurally ready for lDDT until those files are supplied and checked. A topology file or index file alone does not establish that the lDDT structural objective can use that receptor.

## References and citation

The full-sequence and numbered GPCRdb reference alignments are provided under `Data/GPCRdb_reference_alignments/`. The numbered TM1–TM7 views are intended for comparisons that require generic-numbered transmembrane positions. Reference alignments are not used as Transept optimization objectives.

The previous archival release remains available:

- **Archived version:** 1.0.0
- **Version DOI:** [10.5281/zenodo.23243974](https://doi.org/10.5281/zenodo.23243974)
- **Concept DOI:** [10.5281/zenodo.23243973](https://doi.org/10.5281/zenodo.23243973)

Version 2.0.0 has not yet been deposited in Zenodo. Do not cite the candidate tree as a released v2.0.0 until a versioned GitHub release and its Zenodo record have been published and verified.

**Citation for the archived v1.0.0 dataset**

Zambrano-Vega, C., Cedeño-Muñoz, J., & Nebro, A. J. (2026). *A Curated Dataset of Human GPCR Sequences, AlphaFold-Predicted Structures, Transmembrane Topologies, and Reference Alignments for Structural Bioinformatics* (Version 1.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.23243974

**Methodological predecessor**

Cedeño-Muñoz, J., Zambrano-Vega, C., & Nebro, A. J. (2025). TMP-M2Align: A Topology-Aware Multiobjective Approach to the Multiple Sequence Alignment of Transmembrane Proteins. *Algorithms, 18*(10), 640. https://doi.org/10.3390/a18100640

## License

The archived v1.0.0 record is distributed under CC BY 4.0. Upstream sequence, annotation and structure resources retain their own terms and attribution requirements. Users must comply with the applicable upstream conditions when reusing those records.
