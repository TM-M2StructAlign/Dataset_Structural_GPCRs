# Original added Class A panels: locally generated precomputed MSAs (20 December 2026)

This work covers only the six additional original panels requested in reviewer major issue R1-M1, 32 unique receptors. It does not modify the original nine historical panels, the 28 state-labelled panels, or any original sequence, topology, PDB, distance matrix, index or reference. The 32 original PDBs were checked for chain C-alpha sequence equality with their complete FASTA and consecutive 1-based residue numbers. All source inputs were downloaded at repository commit `0185a8df0d1331411d9e370b68b3cd73b525321b` and checked against their Git blob SHA-1.

## Results

60 of 66 method/panel combinations have a valid newly computed alignment; the existing six center-star controls are preserved and not counted.

| Panel | Verified |
| --- | ---: |
| Melatonin | 10/11 |
| Nucleotide | 10/11 |
| Steroid | 10/11 |
| Alicarboxylic_acid | 10/11 |
| Retinal | 10/11 |
| Proton | 10/11 |

| Aligner | Verified |
| --- | ---: |
| clustalw | 6/6 |
| kalign | 6/6 |
| mafft | 6/6 |
| muscle5 | 6/6 |
| tcoffee | 6/6 |
| caretta | 6/6 |
| foldmason | 6/6 |
| mtmalign | 6/6 |
| mustang | 6/6 |
| usalign | 6/6 |
| tmaligner | 0/6 |

- Melatonin, tmaligner: not_executed — No local executable/source available.
- Nucleotide, tmaligner: not_executed — No local executable/source available.
- Steroid, tmaligner: not_executed — No local executable/source available.
- Alicarboxylic_acid, tmaligner: not_executed — No local executable/source available.
- Retinal, tmaligner: not_executed — No local executable/source available.
- Proton, tmaligner: not_executed — No local executable/source available.

The initial Nucleotide MUSTANG run hit its 240-second timeout; a 600-second retry completed and its output passed validation. No replacement for the TM-Aligner membrane-sequence method was invented; its published article points to the online server (Bhat et al., 2017, https://doi.org/10.1038/s41598-017-13083-y). A runnable local distribution was not identified and no external server job was submitted.

## Provenance and validation

ClustalW 2.1, Kalign 3.4.0, MAFFT 7.525, MUSCLE5 5.3, T-Coffee 13.41 (sequence-only slow_pair), Caretta 0.1.2, FoldMason 4-dd3c235, mTM-align 20220104, MUSTANG 3.2.4 and US-align 20261019 were run locally. The pinned packages/binary archives and source URLs, hashes, actual commands, timings, raw FASTA and logs are recorded. Kalign 3.6 was rejected because of a glibc version mismatch. Caretta 0.2.0 was not used due to a Geometricus dependency mismatch; Caretta 0.1.2 with ProDy 2.6.1 required an explicitly recorded compatibility patch that only converts Path to str in PDB file read/write calls, leaving alignment logic unchanged. The Caretta batch invokes the same parameters and API as the official CLI after a single Numba compilation.

Every accepted FASTA has exactly the input IDs, identical ungapped amino acids for every sequence and equal alignment row widths. Normalization consists only of stripping known structural filename/chain suffixes, uppercasing, normalizing gap symbols, removing entirely empty columns, and ordering records according to the input FASTA. US-align report lines are not sequence residues. No missing residues were inferred or filled. Output filenames follow `Data/precomputed/<panel>/<method>_<panel>.fasta`. The alignments were newly generated using the actual programs, not projected or taken from reference alignments. No objective score was calculated or inserted into the historical score table. Original non-state structures remain subject to the activation-state limitation.

## Reproduction

Linux x86_64, Debian 13, Python 3.12; commands and tool versions are in `alignment_manifest.csv` and `tool_sources.json`. From a repository checkout, with the six original input panels:

```bash
python Data/audit/class_a_precomputed_2026-12-20/install_aligners.py --tools ./msa_tools --with-caretta
python Data/audit/class_a_precomputed_2026-12-20/run_aligners.py --data Data --tools msa_tools --jobs msa_jobs --methods clustalw kalign mafft muscle5 tcoffee foldmason mtmalign mustang usalign --workers 5 --timeout 600
OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 ./msa_tools/carettaenv/bin/python Data/audit/class_a_precomputed_2026-12-20/run_caretta_batch.py --data Data --jobs msa_jobs --panels Melatonin Nucleotide Steroid Alicarboxylic_acid Retinal Proton
python Data/audit/class_a_precomputed_2026-12-20/validate_alignments.py --data Data --jobs msa_jobs --output verified_msa
```

Run with new job/output directories to avoid stale raw files. The generated output can be reviewed and copied under Data; do not insert missing methods as fake results. Different software versions, compiler, hardware or stochastic settings can affect alignments. These are validated alignment inputs, not a fresh end-to-end Transept optimization or an independent score comparison. The author deferred the active/inactive panels to a later step.

Files: `alignment_manifest.csv`, `input_manifest.csv`, `tool_sources.json`, `caretta_requirements.txt`, `execution_evidence.tar.gz`, installer/runner/validator scripts. The raw archive contains per-panel command records, standard output/error and raw alignments, including initial failed attempts.
