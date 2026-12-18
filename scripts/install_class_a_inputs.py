"""Install audited Class A inputs in the benchmark layout read by Transept."""

import argparse
from collections import defaultdict
import csv
from io import StringIO
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from audit_structures_phase2 import fasta, table, topologies
from prepare_phase4_class_a_new import HELICES, STATES, digest, inputs
from prepare_phase4_pilot import read_fasta
from dataset_paths import reference_root

PRIMARY_STATE = "inactive"
FALLBACK_TOPOLOGY = {"opsb_human", "opsr_human"}


def projected_mask(sequence, bounds):
    if {row["segment"] for row in bounds} != HELICES or len(bounds) != 7:
        raise ValueError("Expected exactly one curated range per transmembrane helix")
    labels = ["U"] * len(sequence)
    last_end = 0
    sequence_sha = digest(sequence.encode())
    for row in sorted(bounds, key=lambda r: r["segment"]):
        start, end = int(row["start"]), int(row["end"])
        if (not last_end < start <= end <= len(sequence)
                or int(row["source_aa"]) != len(sequence)
                or row["source_sequence_sha256"] != sequence_sha):
            raise ValueError(f"Curated helix cannot be mapped to the exact FASTA: {row}")
        labels[start - 1:end] = "M" * (end - start + 1)
        last_end = end
    return "".join(labels)


def topology_inputs(db, targets):
    deep_source = "audit/phase3/sources/supplemental_deeptmhmm.3line"
    evidence = "audit/phase3/sources/gpcrdb_segment_controls.csv"
    deep = topologies(db / deep_source)
    bounds = defaultdict(list)
    for row in table(db / evidence):
        if row["id"] in FALLBACK_TOPOLOGY and row["segment"] in HELICES:
            bounds[row["id"]].append(row)
    labels, provenance = {}, {}
    for name, target in targets.items():
        sequence = target["seq"]
        if name in deep:
            seq, mask = deep[name]
            if seq != sequence or not set(mask) <= set("MIOSU") or "M" not in mask:
                raise ValueError(f"DeepTMHMM does not match the benchmark FASTA for {name}")
            source, path, url = "DeepTMHMM_exact_sequence", deep_source, ""
        else:
            mask = projected_mask(sequence, bounds[name])
            source, path, url = "GPCRdb_TM1_TM7_mask", evidence, bounds[name][0]["source_url"]
        labels[name] = mask
        provenance[name] = dict(
            panel=target["panel"], id=name, source=source, evidence=path, source_url=url,
            sequence_sha256=target["sha256"], mask_sha256=digest(mask.encode()),
            tm_ranges_1_based=";".join(f"{r.start() + 1}-{r.end()}" for r in re.finditer(r"M+", mask)),
        )
    return labels, provenance


def fasta_bytes(records):
    return "".join(f">{name}\n{seq}\n" for name, seq in records.items()).encode("ascii")


def topology_bytes(records, masks, provenance):
    lines = []
    for name, seq in records.items():
        source = provenance[name]["source"]
        lines.extend((f">{name} | {source}", seq, masks[name]))
    return ("\n".join(lines) + "\n").encode("ascii")


def csv_bytes(rows):
    fh = StringIO(newline="")
    writer = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return fh.getvalue().encode("utf-8")


def load_controls(audit):
    found = {}
    for row in table(audit / "external_numbered_tm_scores.csv"):
        path = audit / row["relative_file"]
        key = row["panel"], row["cohort"]
        if key in found or digest(path.read_bytes().replace(b"\r\n", b"\n")) != row["sha256"]:
            raise ValueError(f"Control alignment fails provenance check: {path}")
        found[key] = (path, row)
    return found


def integrate(db):
    targets, panels, _ = inputs(db)
    masks, topology = topology_inputs(db, targets)
    audit = db / "audit/phase4/class_a_new"
    selection = db / "audit/phase2/class_a_selection"
    models = {(r["id"], r["reported_state"]): r for r in table(selection / "model_selection.csv")
              if r["decision"].startswith("selected_")}
    derived = {(r["id"], r["state"]): r for r in table(audit / "derived_matrices.csv")}
    if derived.keys() != models.keys() or {r[0] for r in models} != set(targets):
        raise ValueError("Selected models and derived inputs have different membership")
    controls = load_controls(audit)
    pairs = {name for name in targets if all((name, state) in models for state in STATES)}
    if pairs != set(targets) - {"opsr_human"}:
        raise ValueError("Paired receptor list changed since the approved staging step")

    staged, inventory = {}, []
    for profile, prefix in [("primary", Path()), *[(s, Path("conditions") / s) for s in STATES]]:
        for panel, group in sorted(panels.items()):
            sequences = {name: seq for name, seq in group.items() if profile == "primary" or name in pairs}
            if not sequences:
                continue
            if profile != "primary":
                staged[prefix / "sequences/fasta" / f"{panel}.fasta"] = fasta_bytes(sequences)
            staged[prefix / "sequences/tmregions" / f"{panel}_predicted_topologies.3line"] = (
                topology_bytes(sequences, masks, topology)
            )
            cohort = "full" if len(sequences) == len(group) else "paired"
            alignment, source = controls[panel, cohort]
            aligned = read_fasta(alignment)
            if ({name: seq.replace("-", "") for name, seq in aligned.items()} != sequences
                    or len({len(seq) for seq in aligned.values()}) != 1):
                raise ValueError(f"Unexpected sequences or columns in {alignment}")
            seed_path = prefix / "precomputed" / panel / alignment.name
            staged[seed_path] = fasta_bytes(aligned)

            for name in sequences:
                state = profile
                if profile == "primary":
                    state = PRIMARY_STATE if name in pairs else "unassigned"
                key = name, state
                raw, selected = derived[key], models[key]
                if raw["pdb_sha256"] != selected["pdb_sha256"]:
                    raise ValueError(f"The derived PDB differs from the selected model for {name} {state}")
                paths = {}
                for origin in ("pdb", "matrix", "index"):
                    src = Path(raw[origin])
                    payload = (audit / src).read_bytes().replace(b"\r\n", b"\n")
                    if digest(payload) != raw[f"{origin}_sha256"]:
                        raise ValueError(f"Derived artifact hash mismatch: {src}")
                    path = prefix.joinpath(*src.parts[1:])
                    staged[path] = payload
                    paths[origin] = path.as_posix()
                inventory.append(dict(
                    dataset_root=prefix.as_posix(), panel=panel, id=name, model_state=state,
                    model_source=selected["source"], model_method=selected["method"],
                    model_date=selected["model_date"], model_url=selected["source_url"],
                    chain=selected["chain"], sequence_sha256=selected["sequence_sha256"],
                    topology_source=topology[name]["source"], topology_sha256=topology[name]["mask_sha256"],
                    pdb=paths["pdb"], pdb_sha256=raw["pdb_sha256"],
                    matrix=paths["matrix"], matrix_sha256=raw["matrix_sha256"],
                    index=paths["index"], index_sha256=raw["index_sha256"],
                    control_alignment=seed_path.as_posix(), control_sha256=source["sha256"],
                ))

    ref = db / "audit/phase3"
    reference_dir = reference_root(db).relative_to(db)
    for view in table(ref / "reference_views.csv"):
        key = Path(view["mask"]) / view["panel"]
        for suffix in (".fasta", ".columns.csv"):
            path = key.with_suffix(suffix)
            staged[reference_dir / path] = (ref / path).read_bytes().replace(b"\r\n", b"\n")
    for name in ("numbered_residue_map.csv", "reference_views.csv"):
        staged[reference_dir / name] = (ref / name).read_bytes().replace(b"\r\n", b"\n")

    staged[Path("sequences/tmregions/topology_sources.csv")] = csv_bytes(list(topology.values()))
    staged[Path("structural_inputs.csv")] = csv_bytes(inventory)
    for path, payload in staged.items():
        target = db / path
        if target.exists() and target.read_bytes().replace(b"\r\n", b"\n") != payload:
            raise ValueError(f"Existing file differs from the audited input: {target}")
    for path, payload in staged.items():
        target = db / path
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with NamedTemporaryFile(dir=target.parent, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(payload)
            temporary.replace(target)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    print(f"Installed or verified {len(staged)} files across the primary and paired dataset layouts.")
    print(f"{len(targets)} primary structural records, {len(pairs)} active and {len(pairs)} inactive.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path, help="Benchmark data root with the phased audits")
    integrate(parser.parse_args().db.resolve())


if __name__ == "__main__":
    main()
