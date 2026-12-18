"""Verify Class A distance files and sequence controls against their exact inputs."""

import argparse
from collections import defaultdict
import csv
from itertools import combinations
from math import hypot
from pathlib import Path

from audit_structures_phase2 import AA, fasta, table
from evaluate_phase4_tm import predicted_pairs
from prepare_phase4_class_a_new import digest, HELICES, save_csv
from prepare_phase4_pilot import CUTOFF, read_fasta


def check_matrix(output, row):
    name, size = row["id"], int(row["dimension"])
    for key in ("pdb", "matrix", "index"):
        file = output / row[key]
        if digest(file.read_bytes()) != row[f"{key}_sha256"]:
            raise ValueError(f"Hash of {file} differs from its manifest")
    indices = (output / row["index"]).read_text(encoding="ascii").splitlines()
    if list(map(int, indices)) != list(range(1, size + 1)):
        raise ValueError(f"Unexpected C-alpha index for {name}")
    sequence = fasta(output / row["state"] / "sequences/fasta" / f"{row['panel']}.fasta")[name]
    pdb_lines = (output / row["pdb"]).read_text(encoding="ascii").splitlines()
    atoms = [line for line in pdb_lines if line.startswith("ATOM  ") and line[12:16].strip() == "CA"
             and line[21] == "A" and line[16] in {" ", "A"}]
    if ([int(line[22:26]) for line in atoms] != list(map(int, indices))
            or "".join(AA[line[17:20]] for line in atoms) != sequence):
        raise ValueError(f"Index or sequence fails PDB verification for {name}")
    coords = [tuple(float(line[i:i + 8]) for i in (30, 38, 46)) for line in atoms]

    with (output / row["matrix"]).open(encoding="ascii", newline="") as handle:
        for values, (x, y, z) in zip(csv.reader(handle), coords, strict=True):
            for value, (p, q, r) in zip(values, coords, strict=True):
                expected = min(CUTOFF, hypot(x - p, y - q, z - r))
                if not abs(float(value) - expected) <= 0.000050001:
                    raise ValueError(f"Distance does not follow C-alpha coordinates for {name}")
    return size ** 2


def score_controls(db, output):
    sites = defaultdict(dict)
    for row in table(db / "audit/phase3/numbered_residue_map.csv"):
        if row["segment"] in HELICES:
            sites[row["id"]][int(row["benchmark_position"])] = (
                row["segment"], row["scheme"], row["generic_number"], row["aa"]
            )
    comparison = []
    for provenance in table(output / "alignment_provenance.csv"):
        panel, cohort = provenance["panel"], provenance["cohort"]
        source = ("sequence_inputs" if cohort == "full" else "active/sequences/fasta")
        sequences = fasta(output / source / f"{panel}.fasta")
        filename = output / provenance["relative_file"]
        alignment = read_fasta(filename)
        if (list(alignment) != list(sequences) or len({len(s) for s in alignment.values()}) != 1
                or any(alignment[name].replace("-", "") != seq for name, seq in sequences.items())):
            raise ValueError(f"Invalid de novo control at {filename}")

        if cohort == "paired" or panel != "Retinal":
            for state in ("active", "inactive"):
                state_alignment = output / state / "precomputed" / panel / filename.name
                if filename.read_bytes() != state_alignment.read_bytes():
                    raise ValueError(f"State alignment differs from the sequence control: {state_alignment}")

        for name, sequence in sequences.items():
            if any(sequence[p - 1] != item[3] for p, item in sites[name].items()):
                raise ValueError(f"Numbered reference differs from FASTA for {name}")
        inverse = {name: {label[:3]: pos for pos, label in sites[name].items()} for name in sequences}
        if any(len(inverse[name]) != len(sites[name]) for name in sequences):
            raise ValueError("Duplicate residue number in the TM1-TM7 mask")
        gold = {(a, pos, b, inverse[b][label]) for a, b in combinations(sequences, 2)
                for label, pos in inverse[a].items() if label in inverse[b]}
        predicted = predicted_pairs(alignment, sites, sequences)
        matches = len(gold & predicted)
        comparison.append(provenance | dict(
            columns=len(next(iter(alignment.values()))), reference_pairs=len(gold),
            predicted_pairs=len(predicted), true_positive=matches,
            precision=f"{matches / len(predicted):.9f}" if predicted else "",
            recall=f"{matches / len(gold):.9f}",
            pair_f1=f"{2 * matches / (len(gold) + len(predicted)):.9f}",
            sha256=digest(filename.read_bytes()),
        ))
    save_csv(output / "external_numbered_tm_scores.csv", comparison)
    return len(comparison)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    records = table(args.output / "derived_matrices.csv")
    values = sum(check_matrix(args.output, row) for row in records)
    controls = score_controls(args.db, args.output)
    print(f"Verified {len(records)} matrices and indices, {values:,} distance values and {controls} sequence controls.")


if __name__ == "__main__":
    main()
