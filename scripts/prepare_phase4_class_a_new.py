"""Select sequence-matched Class A models and generate isolated Transept inputs."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from math import dist, isfinite
from pathlib import Path
import re
from shutil import copyfile
from statistics import mean
from zipfile import ZipFile

from audit_structures_phase2 import AA, csv_file, fasta, table, topologies
from prepare_phase4_pilot import distances, write_fasta

STATES = ("active", "inactive")
HELICES = {f"TM{index}" for index in range(1, 8)}
MODEL = re.compile(
    r"ClassA_(?P<id>[a-z0-9]+_human)_(?P<state>Active|Inactive)_"
    r"(?P<method>AFMS|AF)_(?P<date>\d{4}-\d{2}-\d{2})_GPCRdb\.pdb"
)
METHODS = {"AFMS": "AlphaFold2-Multistate", "AF": "AlphaFold2"}
TABLE_URL = "https://gpcrdb.org/structure/homology_models/"
STATE_URL = "https://gpcrdb.org/structure/structure_models/receptor/"


def digest(payload):
    return sha256(payload).hexdigest()


def save_csv(path, rows):
    csv_file(path, list(rows[0]), rows)


def read_atoms(payload):
    residues, coordinates, confidence = {}, {}, {}
    for line in payload.decode("ascii").splitlines():
        if line.startswith("ENDMDL"):
            break
        if not line.startswith("ATOM  ") or line[16] not in {" ", "A"}:
            continue
        if line[21] != "A":
            continue
        atom = line[12:16].strip()
        if atom not in {"CA", "C"}:
            continue
        if line[26] != " ":
            raise ValueError(f"Insertion code in receptor chain: {line}")
        position = int(line[22:26])
        if atom == "CA":
            if position in residues:
                raise ValueError(f"Duplicate C-alpha: {line}")
            residues[position] = AA[line[17:20]]
            xyz = tuple(float(line[column:column + 8]) for column in (30, 38, 46))
            if not all(map(isfinite, xyz)):
                raise ValueError(f"Nonfinite coordinate: {line}")
            coordinates[position] = xyz
        else:
            if position in confidence:
                raise ValueError(f"Duplicate carbonyl carbon: {line}")
            confidence[position] = float(line[60:66])
    return residues, coordinates, confidence


def assess(model, target, numbered):
    payload = model["payload"].replace(b"\r\n", b"\n")
    residues, coords, confidence = read_atoms(payload)
    sequence = target["seq"]
    expected = set(range(1, len(sequence) + 1))
    differences = [
        f"{sequence[position - 1]}{position}{residues[position]}"
        for position in sorted(expected & residues.keys())
        if residues[position] != sequence[position - 1]
    ]
    layout_ok = set(residues) == expected
    exact_sites = {
        position for position, (_, aa, _) in numbered.items()
        if residues.get(position) == aa
    }
    if len(confidence) != len(residues) or set(confidence) != set(residues):
        raise ValueError(f"Missing carbonyl confidence for {model['id']} {model['state']}")
    if not all(0 <= value <= 100 for value in confidence.values()):
        raise ValueError(f"Invalid pLDDT for {model['id']} {model['state']}")
    sites_with_ca = set(numbered) & set(coords)
    outcome = "rejected_sequence_mismatch"
    if not layout_ok:
        outcome = "rejected_numbering_or_coverage"
    elif not differences and exact_sites == set(numbered):
        outcome = "selected_paired" if model["state"] in STATES else "selected_unassigned"
    row = dict(
        panel=target["panel"], id=model["id"], source=model["source"],
        source_archive_member=model["member"], source_url=model["url"],
        reported_state=model["state"], method=model["method"], model_date=model["date"],
        chain="A", sequence_aa=len(sequence), ca_count=len(coords),
        ca_complete_numbering=layout_ok, sequence_mismatches=";".join(differences),
        numbered_tm_sites=len(numbered), numbered_tm_ca=len(sites_with_ca),
        numbered_tm_exact_ca=len(exact_sites),
        numbered_tm_helices=";".join(sorted({numbered[p][0] for p in exact_sites})),
        sequence_sha256=target["sha256"], pdb_sha256=digest(payload),
        plddt_atom="C", mean_numbered_tm_plddt=f"{mean(confidence[p] for p in sites_with_ca):.3f}",
        decision=outcome,
    )
    return row, payload, coords


def inputs(db):
    manifest = [row for row in table(db / "sequences/manifest.csv")
                if row["source"] == "gpcrdb_candidate"]
    panels = {row["panel"]: fasta(db / "sequences/fasta" / f"{row['panel']}.fasta")
              for row in manifest}
    targets = {}
    for row in manifest:
        name = row["id"]
        sequence = panels[row["panel"]][name]
        if name in targets or len(sequence) != int(row["aa"]) or digest(sequence.encode()) != row["sha256"]:
            raise ValueError(f"Invalid Class A manifest entry for {name}")
        targets[name] = row | {"seq": sequence}
    numbered = defaultdict(dict)
    for row in table(db / "audit/phase3/numbered_residue_map.csv"):
        name, segment = row["id"], row["segment"]
        if name not in targets or segment not in HELICES:
            continue
        position = int(row["benchmark_position"])
        if (position in numbered[name] or targets[name]["panel"] != row["panel"]
                or targets[name]["seq"][position - 1] != row["aa"]):
            raise ValueError(f"Invalid numbered reference for {name} at {position}")
        numbered[name][position] = (segment, row["aa"], row["generic_number"])
    for name in targets:
        if {segment for segment, _, _ in numbered[name].values()} != HELICES:
            raise ValueError(f"No complete numbered 7TM reference for {name}")
    return targets, panels, numbered


def diagnostics(name, coords, numbered):
    positions = {label: position for position, (_, _, label) in numbered.items()}
    data = {}
    deltas = []
    for label in ("6x34", "6x30"):
        distances_by_state = [
            dist(coords[name, state][positions["3x50"]], coords[name, state][positions[label]])
            for state in STATES
        ]
        active, inactive = distances_by_state
        delta = active - inactive
        tag = label.replace("x", "_")
        data |= {f"active_3x50_{tag}_angstrom": f"{active:.4f}",
                 f"inactive_3x50_{tag}_angstrom": f"{inactive:.4f}",
                 f"active_minus_inactive_{tag}_angstrom": f"{delta:.4f}"}
        deltas.append(delta)
    if all(delta < -0.5 for delta in deltas):
        flag = "both_shorter_in_active"
    elif all(delta >= 0.5 for delta in deltas):
        flag = "both_longer_in_active"
    else:
        flag = "small_or_mixed"
    return data | {"geometry_flag": flag}


def gpcrdb_models(archive, targets):
    with ZipFile(archive) as models:
        seen = set()
        for member in sorted(models.namelist()):
            match = MODEL.fullmatch(member)
            if not match:
                raise ValueError(f"Unexpected member in GPCRdb ZIP: {member}")
            name, state, method, date = match.groups()
            state = state.lower()
            if name not in targets or (name, state) in seen:
                raise ValueError(f"Unexpected or duplicate GPCRdb model for {name} {state}")
            seen.add((name, state))
            yield dict(id=name, state=state, method=METHODS[method], date=date,
                       payload=models.read(member), member=member, source="GPCRdb",
                       url=f"{STATE_URL}{name}_{state}")
        if seen != {(name, state) for name in targets for state in STATES}:
            raise ValueError("GPCRdb ZIP does not contain two models for each receptor")


def fallback_opsr(db):
    name = "opsr_human"
    prior, = [r for r in table(db / "audit/phase2/structural_manifest.csv") if r["id"] == name]
    member = "audit/phase2/" + prior["local_pdb"]
    data = (db / member).read_bytes()
    if (prior["model_accession"] != "P04000"
            or digest(data.replace(b"\r\n", b"\n")) != prior["pdb_sha256"]):
        raise ValueError("The exact-sequence OPSR AlphaFold DB control was changed")
    return dict(id=name, state="unassigned", method="AlphaFold DB", date="2025-08-01",
                payload=data, member=member, source="AlphaFold DB",
                url="https://alphafold.ebi.ac.uk/entry/P04000")


def derive(output, selected, panels, annotations):
    derivatives, readiness = [], []
    for panel, sequences in panels.items():
        write_fasta(output / "sequence_inputs" / f"{panel}.fasta", sequences)
        for state in (*STATES, "unassigned"):
            cohort = {name: seq for name, seq in sequences.items() if (name, state) in selected}
            if not cohort:
                continue
            state_root = output / state
            write_fasta(state_root / "sequences/fasta" / f"{panel}.fasta", cohort)
            missing = sorted(cohort.keys() - annotations.keys())
            for name in cohort.keys() & annotations.keys():
                seq, labels = annotations[name]
                if seq != cohort[name] or "M" not in labels:
                    raise ValueError(f"DeepTMHMM annotation failed sequence check for {name}")
            if not missing:
                topology = state_root / "sequences/tmregions" / f"{panel}_predicted_topologies.3line"
                topology.parent.mkdir(parents=True, exist_ok=True)
                topology.write_text("".join(f">{n}\n{seq}\n{annotations[n][1]}\n" for n, seq in cohort.items()),
                                    encoding="ascii", newline="\n")
            readiness.append(dict(panel=panel, state=state, receptors=len(cohort),
                                  deeptmhmm_exact=len(cohort) - len(missing), missing_deeptmhmm=";".join(missing),
                                  ready_for_paired_transept=state in STATES and not missing and len(cohort) >= 2))
            for name, sequence in cohort.items():
                payload, coords = selected[name, state]
                pdb = state_root / "alphafold_pdb" / panel / f"{name}.pdb"
                pdb.parent.mkdir(parents=True, exist_ok=True)
                pdb.write_bytes(payload)
                matrix_dir = state_root / "distances" / panel
                distances(matrix_dir, name, [coords[p] for p in range(1, len(sequence) + 1)])
                matrix = matrix_dir / f"{name}_D.csv"
                index = matrix_dir / f"{name}_idx.csv"
                derivatives.append(dict(
                    panel=panel, id=name, state=state, dimension=len(sequence),
                    pdb=pdb.relative_to(output).as_posix(), pdb_sha256=digest(payload),
                    matrix=matrix.relative_to(output).as_posix(), matrix_sha256=digest(matrix.read_bytes()),
                    index=index.relative_to(output).as_posix(), index_sha256=digest(index.read_bytes()),
                ))
    save_csv(output / "derived_matrices.csv", derivatives)
    save_csv(output / "input_readiness.csv", readiness)


def prepare(db, archive, selection, output, retrieved_utc):
    targets, panels, numbered = inputs(db)
    models = list(gpcrdb_models(archive, targets)) + [fallback_opsr(db)]
    selected, coords, audits = {}, {}, []
    for model in models:
        name, state = model["id"], model["state"]
        row, payload, points = assess(model, targets[name], numbered[name])
        audits.append(row)
        if row["decision"].startswith("selected_"):
            selected[name, state] = (payload, points)
            coords[name, state] = points
    for name in targets:
        observed_states = {state for key, state in selected if key == name}
        if observed_states not in (set(STATES), {"unassigned"}):
            raise ValueError(f"No valid selection or full pair available for {name}")

    saved = selection / "sources/GPCRdb_models.zip"
    saved.parent.mkdir(parents=True, exist_ok=True)
    if archive.resolve() != saved.resolve():
        copyfile(archive, saved)
    save_csv(selection / "source_snapshots.csv", [dict(
        archive=saved.relative_to(selection).as_posix(), sha256=digest(saved.read_bytes()),
        source_url=TABLE_URL, retrieved_utc=retrieved_utc, pdb_members=len(models) - 1,
    )])
    save_csv(selection / "model_selection.csv", audits)
    paired = [dict(panel=targets[name]["panel"], id=name) | diagnostics(name, coords, numbered[name])
              for name in targets if (name, "active") in selected]
    save_csv(selection / "paired_state_diagnostics.csv", paired)
    derive(output, selected, panels, topologies(db / "audit/phase3/sources/supplemental_deeptmhmm.3line"))
    print(f"{len(paired)} exact-sequence pairs, {len(selected) - 2 * len(paired)} unassigned "
          f"controls and {len(selected)} distance matrices and indices.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--retrieved-utc",
                        help="Original acquisition timestamp, defaults to the ZIP mtime")
    args = parser.parse_args()
    retrieved = args.retrieved_utc or datetime.fromtimestamp(
        args.archive.stat().st_mtime, timezone.utc
    ).isoformat(timespec="seconds")
    prepare(args.db, args.archive, args.selection, args.output, retrieved)


if __name__ == "__main__":
    main()
