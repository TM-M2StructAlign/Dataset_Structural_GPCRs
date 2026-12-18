"""Check the relocatable dataset tree and inventory a local release candidate."""

import argparse
import csv
from hashlib import file_digest, sha256
from pathlib import Path, PurePosixPath

from audit_structures_phase2 import csv_file, fasta, table, topologies
from dataset_paths import data_root, reference_root

TEXT_SUFFIXES = {
    ".3line", ".cif", ".csv", ".fasta", ".gff3", ".json", ".log", ".md",
    ".msf", ".pdb", ".py", ".tsv", ".txt",
}


def resolve_file(root, relative):
    portable = PurePosixPath(relative)
    parts = portable.parts
    if not parts or portable.is_absolute() or ".." in parts or "\\" in relative or ":" in relative:
        raise ValueError(f"Expected a portable relative path: {relative}")
    path = root.joinpath(*parts)
    if not path.resolve().is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"Missing or out-of-root candidate file: {path}")
    return path


def validate_panel_inputs(db, panels, entries):
    for row in panels:
        panel = row["panel"]
        sequences = fasta(db / "sequences/fasta" / f"{panel}.fasta")
        annotation = topologies(db / "sequences/tmregions" / f"{panel}_predicted_topologies.3line")
        members = [entry for entry in entries if entry["panel"] == panel]
        if (row["num_sequences"] != str(len(sequences))
                or list(sequences) != [entry["id"] for entry in members]
                or list(annotation) != list(sequences)):
            raise ValueError(f"Panel membership differs across active inputs: {panel}")
        for entry in members:
            name = entry["id"]
            if (annotation[name][0] != sequences[name]
                    or sha256(sequences[name].encode()).hexdigest() != entry["sha256"]):
                raise ValueError(f"Sequence or topology drift for {name}")
    listed_ids = [entry["id"] for entry in entries]
    if len(set(listed_ids)) != len(listed_ids) or sum(int(row["num_sequences"]) for row in panels) != len(entries):
        raise ValueError("FASTA panel inventory and sequence manifest differ")


def validate_aligner_paths(db, panels):
    pdb_root = db / "alphafold_pdb"
    for row in panels:
        panel = row["panel"]
        paths = (pdb_root / f"input_list_{panel}.txt").read_text(encoding="ascii").splitlines()
        lines = (pdb_root / f"{panel}_mustang").read_text(encoding="ascii").splitlines()
        expected = [f"> {panel}", *(f"+ {PurePosixPath(path).name}" for path in paths)]
        if not paths or lines != expected or len(paths) != len(set(paths)):
            raise ValueError(f"Structure aligner lists differ for {panel}")
        for path in paths:
            relative = PurePosixPath(path)
            if relative.parent.as_posix() != panel or relative.suffix != ".pdb":
                raise ValueError(f"Model path refers to the wrong panel: {path}")
            resolve_file(pdb_root, path)
    baselines = table(db / "precomputed/baselines.csv")
    for row in baselines:
        path = row["fasta"]
        if PurePosixPath(path).parent.as_posix() != f"precomputed/{row['dataset']}":
            raise ValueError(f"Baseline index is not relative to its panel: {path}")
        resolve_file(db, path)
    return len(baselines)


def validate_references(db, panels):
    reference = reference_root(db)
    if reference.name != "GPCRdb_reference_alignments":
        raise ValueError(f"The candidate references must use their new directory: {reference}")
    expected = {(row["panel"], view) for row in panels for view in ("tm1_tm7", "tm1_tm7_h8")}
    reference_views = table(reference / "reference_views.csv")
    records = {(row["panel"], row["mask"]) for row in reference_views}
    if expected != records or len(reference_views) != len(records):
        raise ValueError("Numbered views do not cover the expected panel and mask combinations")
    for row in reference_views:
        base = f"{row['mask']}/{row['panel']}"
        resolve_file(reference, f"{base}.fasta")
        resolve_file(reference, f"{base}.columns.csv")
    resolve_file(reference, "numbered_residue_map.csv")
    return len(reference_views)


def validate_installed_structures(db):
    records = table(db / "structural_inputs.csv")
    for row in records:
        for field in ("pdb", "matrix", "index", "control_alignment"):
            path = resolve_file(db, row[field])
            payload = path.read_bytes().replace(b"\r\n", b"\n")
            prefix = "control" if field == "control_alignment" else field
            if sha256(payload).hexdigest() != row[f"{prefix}_sha256"]:
                raise ValueError(f"Audited structural input changed: {path}")
    return len(records)


def inventory(db, manifest):
    for path in sorted(p for p in db.rglob("*") if p.is_file() and p != manifest):
        relative = path.relative_to(db)
        if relative.parts[0] != "audit" and any("_19" in part for part in relative.parts):
            raise ValueError(f"Retired subset resurfaced in the active data: {relative}")
        text = path.suffix.lower() in TEXT_SUFFIXES or path.name.endswith("_mustang") or path.name == "SHA256SUMS"
        if text:
            payload = path.read_bytes().replace(b"\r\n", b"\n")
            digest, size = sha256(payload).hexdigest(), len(payload)
        else:
            with path.open("rb") as stream:
                digest = file_digest(stream, "sha256").hexdigest()
            size = path.stat().st_size
        yield dict(file=relative.as_posix(), sha256=digest, size_bytes=size,
                   hash_mode="lf_normalized" if text else "raw")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=data_root())
    parser.add_argument("--write-inventory", action="store_true",
                        help="Write the checked snapshot manifest after deliberate changes")
    args = parser.parse_args()
    db = args.data_root.resolve()
    panels = table(db / "sequences/panel_inventory.csv")
    entries = table(db / "sequences/manifest.csv")
    validate_panel_inputs(db, panels, entries)
    baselines = validate_aligner_paths(db, panels)
    reference_views = validate_references(db, panels)
    structures = validate_installed_structures(db)

    manifest = db / "audit/phase6/file_manifest.csv"
    contents = list(inventory(db, manifest))
    if args.write_inventory:
        manifest.parent.mkdir(parents=True, exist_ok=True)
        csv_file(manifest, list(contents[0]), contents)
    else:
        expected = table(manifest)
        actual = [{key: str(value) for key, value in row.items()} for row in contents]
        if actual != expected:
            by_file = {row["file"]: row for row in expected}
            changed = [row["file"] for row in actual if by_file.get(row["file"]) != row]
            observed = {row["file"] for row in actual}
            missing = [row["file"] for row in expected if row["file"] not in observed]
            raise ValueError(f"Candidate inventory differs. Added or changed: {changed[:10]}. Missing: {missing[:10]}.")

    print(f"Verified {len(panels)} panels, {len(entries)} sequences, {reference_views} numbered references, "
          f"{baselines} baseline paths, {structures} structural inputs and {len(contents)} files.")


if __name__ == "__main__":
    main()
