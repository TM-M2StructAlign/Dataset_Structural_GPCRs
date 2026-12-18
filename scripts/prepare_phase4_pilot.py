"""Prepare an isolated Transept pilot with sequence-matched GPCRdb conformers."""
import argparse
import csv
from hashlib import sha256
from math import dist
from pathlib import Path
import re
from zipfile import ZipFile

from audit_structures_phase2 import AA, csv_file, table, topologies

PARENT = "classA_003"
COHORT = ("fshr_human", "lshr_human", "tshr_human")
STATES = ("active", "inactive")
DATASET = "glycoprotein_pilot"
METHODS = ("clustalw", "kalign", "mafft", "muscle5", "tcoffee")
CUTOFF = 50.0


def read_fasta(path):
    result = {}
    for block in path.read_text(encoding="ascii").split(">")[1:]:
        header, *lines = block.splitlines()
        identifier = header.split()[0]
        if not identifier or identifier in result:
            raise ValueError(f"Repeated or empty identifier in {path}")
        result[identifier] = "".join(lines).upper().replace(".", "-")
    return result


def select_alignment(path, sequences):
    alignment = read_fasta(path)
    picked = [alignment[name] for name in COHORT]
    if len({len(seq) for seq in picked}) != 1:
        raise ValueError(f"Non-rectangular alignment: {path}")
    if any(seq.replace("-", "") != sequences[name] for name,seq in zip(COHORT,picked)):
        raise ValueError(f"Alignment does not reproduce full sequences: {path}")
    columns = [c for c in zip(*picked) if set(c) != {"-"}]
    return dict(zip(COHORT, ("".join(c) for c in zip(*columns))))


def write_fasta(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f">{name}\n{seq}\n" for name,seq in records.items()),
                    encoding="ascii", newline="\n")


def source_model(archive, sequence, expected_sha):
    with ZipFile(archive) as z:
        pdb = [item for item in z.infolist() if item.filename.endswith(".pdb")]
        if len(pdb) != 1 or Path(pdb[0].filename).name != pdb[0].filename:
            raise ValueError(f"Expected one model in {archive}")
        payload = z.read(pdb[0]).replace(b"\r\n",b"\n")
    digest = sha256(payload).hexdigest()
    if expected_sha and digest != expected_sha:
        raise ValueError(f"PDB changed since its audit: {archive}")
    coords = []
    for line in payload.decode("ascii").splitlines():
        if line.startswith("ENDMDL"):
            break
        if line.startswith("ATOM") and line[12:16].strip()=="CA" and line[16] in {" ","A"}:
            if line[21] != "A" or line[26] != " ":
                raise ValueError(f"Unexpected chain or insertion in {archive}")
            pos = int(line[22:26])
            if pos != len(coords)+1 or pos > len(sequence) or AA.get(line[17:20]) != sequence[pos-1]:
                raise ValueError(f"Unverified C-alpha identity at {pos} in {archive}")
            coords.append(tuple(float(line[i:i+8]) for i in (30,38,46)))
    if len(coords) != len(sequence):
        raise ValueError(f"Incomplete C-alpha coverage in {archive}")
    return payload,digest,coords


def distances(root, name, coords):
    root.mkdir(parents=True, exist_ok=True)
    with (root / f"{name}_D.csv").open("w",encoding="ascii",newline="\n") as matrix:
        for origin in coords:
            matrix.write(",".join(f"{min(dist(origin,p),CUTOFF):.4f}" for p in coords)+"\n")
    (root / f"{name}_idx.csv").write_text("".join(f"{i}\n" for i in range(1,len(coords)+1)),
                                        encoding="ascii",newline="\n")


def prepare(db, output):
    audit = db / "audit/phase2/state_pairs"
    by_model = {(r["id"],r["state"]):r for r in table(audit / "state_model_audit.csv")}
    prior_archives = {r["file"]:r for r in table(audit / "source_snapshots.csv")}
    added = {r["state"]:r for r in table(output / "sources/lshr_sources.csv")}
    reference = read_fasta(db / f"sequences/fasta/{PARENT}.fasta")
    sequences = {key:reference[key] for key in COHORT}
    annotations = topologies(db / f"sequences/tmregions/{PARENT}_predicted_topologies.3line")
    for key in COHORT:
        seq, topology = annotations[key]
        if seq!=sequences[key] or len(seq)!=len(topology) or "M" not in topology:
            raise ValueError(f"Topology does not match {key}")

    write_fasta(output/"input.fasta", sequences)
    all_scores = []
    model_rows = []
    for state in STATES:
        state_root = output / state
        topology_file = state_root / f"sequences/tmregions/{DATASET}_predicted_topologies.3line"
        topology_file.parent.mkdir(parents=True, exist_ok=True)
        topology_file.write_text("".join(f">{k}\n{annotations[k][0]}\n{annotations[k][1]}\n" for k in COHORT),
                                 encoding="ascii",newline="\n")
        pdb_path = state_root / "alphafold_pdb" / DATASET
        pdb_path.mkdir(parents=True,exist_ok=True)
        for name, sequence in sequences.items():
            prior = by_model.get((name,state))
            if prior:
                if prior["sequence_match"]!="exact_full" or prior["chain"]!="A":
                    raise ValueError(f"Phase 2 did not verify {name} {state}")
                archive = audit / "downloads" / prior["archive"]
                expected = prior["pdb_canonical_sha256"]
                provenance = prior_archives[prior["archive"]]
                source_scope = "GPCRdb"
            elif name == "lshr_human":
                provenance = added[state]
                archive = output / "sources" / provenance["file"]
                expected = ""
                source_scope = "pilot"
            else:
                raise ValueError(f"No verified model for {name} {state}")
            if sha256(archive.read_bytes()).hexdigest()!=provenance["zip_sha256"]:
                raise ValueError(f"Archive hash mismatch for {archive}")
            data,pdb_sha,coords=source_model(archive,sequence,expected)
            (pdb_path / f"{name}.pdb").write_bytes(data)
            distances(state_root / "distances" / DATASET, name, coords)
            model_rows.append(dict(state=state,id=name,chain="A",full_length_ca=len(coords),
                sequence_sha256=sha256(sequence.encode()).hexdigest(),pdb_sha256=pdb_sha,
                method=provenance["method"],model_date=provenance["model_date"],
                source_scope=source_scope,archive=archive.relative_to(db if prior else output).as_posix(),
                archive_sha256=provenance["zip_sha256"],
                source_url=provenance["source_url"],use="technical_pilot_only"))
        for method in METHODS:
            original = db / "precomputed" / PARENT / f"{method}_{PARENT}.fasta"
            projected = select_alignment(original,sequences)
            target = state_root / "precomputed" / DATASET / f"projected_{method}_{DATASET}.fasta"
            write_fasta(target,projected)
            all_scores.append(dict(state=state,method=method,role="historical_projection_for_smoke_test",
                original=original.relative_to(db).as_posix(),source_sha256=sha256(original.read_bytes()).hexdigest(),
                alignment=target.relative_to(output).as_posix(),sha256=sha256(target.read_bytes()).hexdigest()))

    csv_file(output/"pilot_structures.csv",list(model_rows[0]),model_rows)
    csv_file(output/"alignment_provenance.csv",list(all_scores[0]),all_scores)
    with (db/"audit/phase3/numbered_residue_map.csv").open(encoding="utf-8",newline="") as f:
        reference_rows = [r for r in csv.DictReader(f) if r["id"] in COHORT and re.fullmatch(r"TM[1-7]",r["segment"])]
    if {r["id"] for r in reference_rows}!=set(COHORT):
        raise ValueError("Incomplete GPCRdb reference for the technical cohort")
    csv_file(output/"numbered_tm_pilot.csv",list(reference_rows[0]),reference_rows)

    inventory = []
    for row in table(db/"sequences/panel_inventory.csv"):
        panel = row["panel"]
        historical = bool(row["historical_gpcrdb_slug"])
        inventory.append(dict(panel=panel,receptors=row["num_sequences"],
            sequence_msa=("reuse_only_after_params_and_sequence_verification" if historical else "compute_after_panel_approval"),
            structural_msa="regenerate_if_model_or_pair_mapping_changes",
            topology_msa="regenerate_if_sequence_or_annotation_changes",
            numbered_evaluation="recompute_using_numbered_reference_and_same_mask",
            status=("glycoprotein_subgroup_smoke_test_only" if panel==PARENT else "awaiting_structural_panel_approval")))
    csv_file(output/"panel_regeneration_inventory.csv",list(inventory[0]),inventory)
    print(f"Prepared {len(model_rows)} independently verified models, {len(all_scores)} projected test alignments and {len(reference_rows)} numbered TM sites.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    prepare(args.db.resolve(),args.output.resolve())


if __name__=="__main__":
    main()
