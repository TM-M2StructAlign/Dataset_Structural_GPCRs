"""Compare pilot alignments with the independently numbered GPCRdb TM reference."""
import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

from audit_structures_phase2 import csv_file, table
from prepare_phase4_pilot import COHORT, DATASET, STATES, read_fasta


def predicted_pairs(alignment, sites, cohort=COHORT):
    offsets = dict.fromkeys(cohort, 0)
    pairs = set()
    for column in zip(*(alignment[key] for key in cohort)):
        retained = []
        for key, aa in zip(cohort, column):
            if aa == "-":
                continue
            offsets[key] += 1
            if offsets[key] in sites[key]:
                retained.append((key, offsets[key]))
        pairs.update((a, i, b, j) for (a,i),(b,j) in combinations(retained,2))
    return pairs


def evaluate(root):
    reference_rows = table(root / "numbered_tm_pilot.csv")
    sites = defaultdict(dict)
    for row in reference_rows:
        name = row["id"]
        position = int(row["benchmark_position"])
        mapping = (row["segment"], row["scheme"], row["generic_number"])
        if position in sites[name] or mapping in sites[name].values():
            raise ValueError(f"Unexpected duplicate mapping for {name} at {position}")
        sites[name][position] = mapping
    if set(sites) != set(COHORT) or not all(sites.values()):
        raise ValueError("The numbered reference is missing members of the pilot")
    inverse = {key: {number:pos for pos,number in mapping.items()} for key,mapping in sites.items()}
    gold = {
        (a, pos, b, inverse[b][label])
        for a,b in combinations(COHORT,2)
        for pos,label in sites[a].items()
        if label in inverse[b]
    }
    if not gold:
        raise ValueError("The benchmark reference has no evaluable pairs")
    sequences = read_fasta(root / "input.fasta")
    for row in reference_rows:
        index=int(row["benchmark_position"])-1
        if sequences[row["id"]][index]!=row["aa"]:
            raise ValueError(f"Reference letter mismatch in {row['id']} at {index+1}")

    scope = Path("precomputed") / DATASET
    paths = sorted((root / STATES[0] / scope).glob("*.fasta"))
    report = []
    duplicate = {}
    for active in paths:
        method = active.stem.removesuffix("_" + DATASET)
        other = root / STATES[1] / scope / active.name
        if active.read_bytes() != other.read_bytes():
            raise ValueError(f"The same sequence-only alignment must be used across states: {method}")
        alignment = read_fasta(active)
        if set(alignment)!=set(COHORT) or len({len(v) for v in alignment.values()})!=1:
            raise ValueError(f"Invalid alignment scope in {active}")
        for name in COHORT:
            if alignment[name].replace("-","")!=sequences[name]:
                raise ValueError(f"Alignment changes the input sequence of {name}")
        evaluation = predicted_pairs(alignment,sites)
        tp = len(gold & evaluation)
        fp = len(evaluation - gold)
        fn = len(gold - evaluation)
        identity = sha256("\n".join(alignment[key] for key in COHORT).encode()).hexdigest()
        entry = dict(method=method,scope="both_state_conditions",reference_pairs=len(gold),predicted_pairs=len(evaluation),
                     true_positive=tp,false_positive=fp,false_negative=fn,
                     precision=f"{tp/len(evaluation):.9f}" if evaluation else "",
                     recall=f"{tp/len(gold):.9f}",
                     pair_f1=f"{2*tp/(2*tp+fp+fn):.9f}",
                     duplicate_of=duplicate.get(identity,""),normalized_alignment_sha256=identity)
        report.append(entry)
        duplicate.setdefault(identity,method)
    if not report or not any(r["true_positive"] for r in report):
        raise ValueError("No valid test alignment with a TP in the numbered mask")
    csv_file(root/"external_numbered_tm_scores.csv",list(report[0]),report)
    print(f"Evaluated {len(report)} alignments against {len(gold)} numbered TM reference pairs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pilot", type=Path)
    evaluate(parser.parse_args().pilot)


if __name__ == "__main__":
    main()
