#!/usr/bin/env python3
"""Verify regenerated Transept roots against the published immutable hashes."""
import argparse, csv, hashlib
from pathlib import Path

def records(path):
    with path.open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def verify(root, relative, expected, expected_size=None):
    path=(root/relative).resolve()
    if root not in path.parents or not path.is_file(): raise ValueError(f"Missing/unsafe path {relative}")
    if expected_size is not None and path.stat().st_size!=int(expected_size):
        raise ValueError(f"Size mismatch {relative}")
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=expected: raise ValueError(f"SHA-256 mismatch {relative}")

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--root",type=Path,required=True)
p.add_argument("--manifest",type=Path,default=Path(__file__).with_name("distance_manifest.csv"))
p.add_argument("--panels",type=Path,default=Path(__file__).with_name("panel_manifest.csv"))
args=p.parse_args();root=args.root.resolve()
rows=records(args.manifest); panels=records(args.panels)
for row in rows:
    for file in ("pdb","matrix","index"):
        verify(root,row[file],row[file+"_sha256"],row.get(file+"_bytes"))
for row in panels:
    for state in ("active","inactive"):
        verify(root,f"{state}/sequences/fasta/{row['panel']}.fasta",row["fasta_sha256"])
        verify(root,f"{state}/sequences/tmregions/{row['panel']}_predicted_topologies.3line",row["topology_3line_sha256"])
print(f"Verified {len(rows)} coordinate/matrix/index triples and {2*len(panels)} matched FASTA/topology panel pairs.")
