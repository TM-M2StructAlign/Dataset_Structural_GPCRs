#!/usr/bin/env python3
"""Put each precomputed aligned FASTA record on one sequence line."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path

from dataset_paths import data_root


def parse_fasta(payload, path):
    records = []
    for line in payload.decode("utf-8-sig").splitlines():
        if not line.strip():
            continue
        if line.startswith(">"):
            if not line[1:].split():
                raise ValueError(f"Empty FASTA identifier in {path}")
            records.append((line, []))
        elif not records or not line.isascii() or not all(c.isalpha() or c in ".-*" for c in line):
            raise ValueError(f"Invalid FASTA row in {path}")
        else:
            records[-1][1].append(line)
    if not records or any(not parts for _, parts in records):
        raise ValueError(f"Missing FASTA records or sequence in {path}")
    return records


def canonical_records(records):
    return [(header, "".join(parts)) for header, parts in records]


def serialize(records):
    return "".join(f"{header}\n{sequence}\n" for header, sequence in records).encode("utf-8")


def identifiers(records):
    return {header[1:].split()[0]: sequence for header, sequence in records}


def build_plan(root):
    plans = []
    source = {}
    for path in sorted((root / "precomputed").rglob("*.fasta")):
        relative = path.relative_to(root)
        panel = relative.parts[1]
        if panel not in source:
            fasta = root / "sequences" / "fasta" / f"{panel}.fasta"
            source[panel] = identifiers(canonical_records(parse_fasta(fasta.read_bytes(), fasta)))
        raw = path.read_bytes()
        records = parse_fasta(raw, path)
        canonical = canonical_records(records)
        aligned = identifiers(canonical)
        widths = {len(sequence) for _, sequence in canonical}
        if len(aligned) != len(records) or len(widths) != 1:
            raise ValueError(f"Duplicate FASTA IDs or unequal aligned lengths in {path}")
        wrapped = any(len(parts) > 1 for _, parts in records)
        rendered = serialize(canonical)
        updated = rendered.replace(b"\n", b"\r\n") if b"\r\n" in raw else rendered
        if canonical != canonical_records(parse_fasta(updated, path)):
            raise ValueError(f"Aligned FASTA content changed in {path}")
        report = {
            "file": relative.as_posix(),
            "panel": panel,
            "records": len(records),
            "alignment_columns": next(iter(widths)),
            "same_ids_as_panel": str(aligned.keys() == source[panel].keys()).lower(),
            "shared_ids_with_sequence_differences": sum(
                aligned[name].replace("-", "").replace(".", "").upper() != source[panel][name].upper()
                for name in aligned.keys() & source[panel].keys()
            ),
            "canonical_alignment_sha256": sha256(rendered).hexdigest(),
        }
        plans.append((path, raw, updated if wrapped else raw, report))
    if not plans:
        raise ValueError(f"No precomputed alignments found under {root}")
    return plans


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=data_root())
    parser.add_argument("--check", action="store_true", help="Verify formatting and the recorded audit")
    args = parser.parse_args()
    root = args.data_root.resolve()
    plans = build_plan(root)
    changes = [(path, original, updated) for path, original, updated, _ in plans if original != updated]
    audit = root / "audit" / "phase7" / "precomputed_fasta_audit.csv"
    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(plans[0][3]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(report for _, _, _, report in plans)
    report = buffer.getvalue()

    if args.check:
        if changes or audit.read_text(encoding="utf-8") != report:
            raise ValueError("Precomputed FASTA formatting or audit differs")
    else:
        for path, original, updated in changes:
            if path.read_bytes() != original:
                raise ValueError(f"Precomputed alignment changed while being audited: {path}")
            temporary = path.with_suffix(".fasta.tmp")
            temporary.write_bytes(updated)
            temporary.replace(path)
        audit.parent.mkdir(parents=True, exist_ok=True)
        audit.write_text(report, encoding="utf-8", newline="\n")
    print(f"Checked {len(plans)} alignments and {sum(p[3]['records'] for p in plans)} records. "
          f"Alignments requiring reformatting: {len(changes)}.")


if __name__ == "__main__":
    main()
