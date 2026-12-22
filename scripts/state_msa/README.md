# State-specific alignments after v2.0.0

This post-v2.0.0 revision tracks 28 panels (226 receptors in each state). The Zenodo DOI in the root README refers only to v2.0.0. Existing projections are retained. Files in Data/precomputed/<panel>/<method>_<panel>.fasta use the same IDs and ungapped sequences as the panel FASTA. Sequence methods are projections from the parent panel with all-gap columns removed. The structural methods run separately on each state's PDB files.

The inventory lists all 280 combinations. Pending cells have no output hash. Scores in scores.csv are individual seed evaluations with Transept-core 50ce3074a76941154fd268ef1f875d2ad65f6ff5, Java 21, VERIFIED mapping, without repair or optimization. Only matching file hashes are counted. These values do not establish algorithm superiority.

## Reproduction

Use Debian x86-64 with AVX2, Python 3.12 and a C++ compiler. Copy this directory to a separate working directory. Place a checkout of TM-M2StructAlign/Dataset_Structural_GPCRs at 323fef66b2ed3e33d30196074b21cbf292fcf446 in bench and copy bench/Data to work/Data. Run from the working directory.

    bash install.sh
    python seq.py
    python resume.py 2 foldmason mtmalign usalign mustang
    env/bin/python resume.py 1 caretta

The download checksums are mandatory. The upstream USalign master URL may change. Use the matching archive. For a continuation, overlay the updated Data directory onto work/Data before running resume.py. Existing outputs are checked and skipped. Caretta 0.1.2 uses a wrapper flattening single-column weights before scalar addition. The first six two-receptor runs used the original wrapper. The requirements file records the original checkpoint environment. See resume-environment.txt for the continuation.

Set CP to compiled Transept-core classes and runtime dependencies. Run with JDK 21.

    javac -cp "$CP" Verify.java
    java -Xmx2400m -cp ".:$CP" Verify $(basename -a work/Data/alphafold_pdb/*active) > results.csv

Verify.java checks existing files only. Confirm all 280 unique combinations and match hashes before treating the collection as complete.

For classA_001_active, mTM-align was terminated during downstream output processing. Its complete result.fasta had already been closed before the MSTA summary (TMM.cpp, save_seq). All 33 records and 3,834 alignment columns passed FASTA validation. No superimposed coordinate files from this attempt are distributed.

For memory-limited reruns, release each distance matrix after computing its score matrix, skip writing pairwise coordinates and stop after closing the final FASTA. The alignment equations and output writer are unchanged. The modified binary reproduced the original aligned sequences exactly for Melatonin_active and Nucleotide_inactive.

    cp -r mTM-align-code low
    python lowmem.py
    make -B -C low/src
    python lowtest.py
    MTM_BINARY=low/src/mTM-align python resume.py 1 mtmalign

The memory-limited build was used for classA_002_active and classA_002_inactive. See lowmem.py for the exact source changes.
