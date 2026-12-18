"""Locate the benchmark data independently of the current working directory."""

import os
from pathlib import Path


def data_root():
    override = os.environ.get("BENCHMARK_DATA_ROOT")
    if override:
        return Path(override).expanduser().resolve()
    checkout = Path(__file__).resolve().parents[1]
    current = checkout / "Data"
    legacy = checkout / "GPCRdb"
    return legacy if not current.is_dir() and legacy.is_dir() else current


def reference_root(db):
    current = db / "GPCRdb_reference_alignments"
    legacy = db / "reference_alignments"
    return legacy if not current.is_dir() and legacy.is_dir() else current
