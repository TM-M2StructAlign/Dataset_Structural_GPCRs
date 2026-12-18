"""Reproduce historical RMSD where possible and audit GPCR structural inputs."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from itertools import combinations
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from typing import Iterator

import numpy as np

from audit_gpcrdb_state_pairs import cif_loop
from audit_structures_phase2 import AA, audit, fasta, table, topologies
from prepare_phase4_class_a_new import HELICES, STATES, digest, read_atoms, save_csv
from prepare_phase4_pilot import read_fasta
from dataset_paths import reference_root


def rmsd_after_fit(first, second):
    """Fit a proper rigid rotation to fixed C-alpha correspondences by Kabsch SVD."""
    first = np.asarray(first, dtype=np.float64)
    second = np.asarray(second, dtype=np.float64)
    if first.shape != second.shape or first.ndim != 2 or first.shape[1] != 3 or len(first) < 3:
        raise ValueError("A rigid fit requires at least three paired 3D coordinates")
    x, y = first - first.mean(axis=0), second - second.mean(axis=0)
    u, _, vt = np.linalg.svd(x.T @ y)
    if np.linalg.det(u @ vt) < 0:
        u[:, -1] *= -1
    residuals = x @ (u @ vt) - y
    return float(np.sqrt(np.mean(np.sum(residuals ** 2, axis=1))))


def fit_self_check():
    original = np.array([[0., 0., 0.], [1., 0., 0.], [0., 2., 0.], [0., 0., 3.]])
    rotation = np.array([[0., 1., 0.], [-1., 0., 0.], [0., 0., 1.]])
    assert rmsd_after_fit(original, original @ rotation + [4., -7., 0.5]) < 1e-12
    reflected = original * [-1., 1., 1.]
    assert rmsd_after_fit(original, reflected) > 0.1
    assert abs(rmsd_after_fit(original, reflected) - rmsd_after_fit(reflected, original)) < 1e-12


def canonical_sha(path):
    return digest(path.read_bytes().replace(b"\r\n", b"\n"))


def pdb_atoms(lines, chain=None):
    return [(int(line[22:26]), AA.get(line[17:20], "X"),
             tuple(float(line[i:i + 8]) for i in (30, 38, 46)))
            for line in lines if line.startswith("ATOM  ") and line[12:16].strip() == "CA"
            and line[16] in {" ", "A"} and (chain is None or line[21] == chain)]


@lru_cache(maxsize=None)
def historical_ca(path):
    return pdb_atoms(path.read_text(encoding="ascii", errors="replace").splitlines()) if path.is_file() else []


def aligned_ca(alignment, atoms):
    nongap = np.array(list(alignment)) != "-"
    if "".join(r[1] for r in atoms) != alignment.replace("-", ""):
        return None
    return nongap, np.cumsum(nongap) - 1, np.array([r[2] for r in atoms])


def aligned_fit(first, second):
    mask_a, idx_a, coords_a = first
    mask_b, idx_b, coords_b = second
    in_both = mask_a & mask_b
    if np.count_nonzero(in_both) < 3:
        return None
    return rmsd_after_fit(coords_a[idx_a[in_both]], coords_b[idx_b[in_both]])


def matrix_rows(path, tool):
    header, *lines = path.read_text(encoding="ascii").splitlines()
    lines = [line.split() for line in lines if line.strip()]
    names = [Path(fields[0]).stem for fields in lines]
    expected = len(names)
    if tool == "caretta":
        header_ok = int(header) == expected
    else:
        header_ok = [Path(s).stem for s in header.split()] == names
    if (not header_ok or len(set(names)) != expected
            or any(len(fields) != expected + 1 for fields in lines)):
        raise ValueError(f"Invalid historical RMSD table: {path}")
    values = np.array([[float(s) for s in fields[1:]] for fields in lines])
    return names, values


def reconstruct_caretta(db, rmsd_file, names, values):
    root = rmsd_file.parent.parent
    alignment = read_fasta(root / f"caretta_{root.name}.fasta")
    alignments = {Path(name).stem: seq for name, seq in alignment.items()}
    normalized = root.name.removesuffix("_19")
    coordinates = {name: aligned_ca(alignments[name], historical_ca(db / "alphafold_pdb" / normalized / f"{name}.pdb"))
                   for name in names if name in alignments}
    residuals = []
    for i, j in combinations(range(len(names)), 2):
        a, b = coordinates.get(names[i]), coordinates.get(names[j])
        if a is None or b is None or not np.isfinite(values[i, j]):
            continue
        calculated = aligned_fit(a, b)
        if calculated is not None:
            residuals.append(abs(calculated - values[i, j]))
    return dict(aligned_receptors_verified=sum(v is not None for v in coordinates.values()),
                recomputed_pairs=len(residuals),
                pairs_matching_output_precision=sum(v <= 0.000050001 for v in residuals),
                largest_abs_pair_delta_angstrom=f"{max(residuals):.8f}" if residuals else "")


def mtm_pdb_blocks(path: Path) -> Iterator[tuple[str, list[str]]]:
    header = r"(?m)^(?:REMARK|MODEL)[ \t]+(?=\S+\.pdb(?:[ \t]|$))"
    for block in re.split(header, path.read_text(encoding="ascii", errors="replace"))[1:]:
        name, *lines = block.splitlines()
        yield Path(name.split()[0]).stem, lines


def mtm_log_and_core(path, names, values):
    folder = path.parent
    log_path = folder / "stdout.log"
    summary = {}
    if log_path.is_file():
        log = log_path.read_text(encoding="utf-8", errors="replace")
        fields = {
            "version": r"mTM-align \(Version ([0-9]+)\)",
            "logged_global_rmsd": r"(?m)^RMSD:\s*(\S+)",
            "logged_core_rmsd": r"(?m)^ccRMSD:\s*(\S+)",
            "logged_core_sites": r"(?m)^Lcore:\s*(\d+)",
        }
        for key, pattern in fields.items():
            match = re.search(pattern, log)
            summary[key] = match.group(1) if match else ""
    core = folder / "cc.pdb"
    blocks = {}
    if core.is_file():
        blocks = {name: [r[2] for r in pdb_atoms(lines)] for name, lines in mtm_pdb_blocks(core)}
    summary["core_pairs_recomputed"] = 0
    summary["recomputed_core_rmsd"] = ""
    summary["abs_core_delta_angstrom"] = ""
    if set(blocks) == set(names) and len({len(v) for v in blocks.values()}) == 1:
        n_atoms = len(next(iter(blocks.values())))
        if n_atoms >= 3 and str(n_atoms) == summary.get("logged_core_sites"):
            core_scores = [rmsd_after_fit(blocks[a], blocks[b]) for a, b in combinations(names, 2)]
            mean = float(np.mean(core_scores))
            summary["core_pairs_recomputed"] = len(core_scores)
            summary["recomputed_core_rmsd"] = f"{mean:.8f}"
            summary["abs_core_delta_angstrom"] = f"{abs(mean - float(summary['logged_core_rmsd'])):.8f}"
    result = folder / "result.pdb"
    alignment = folder / "result.fasta"
    if not alignment.is_file():
        alignment = folder / f"mtmalign_{folder.name}.fasta"
    comparison = {}
    if result.is_file() and alignment.is_file():
        seqs = {Path(key).stem: seq for key, seq in read_fasta(alignment).items()}
        blocks = {name: aligned_ca(seqs[name], pdb_atoms(lines))
                  for name, lines in mtm_pdb_blocks(result) if name in seqs}
        for i, j in combinations(range(len(names)), 2):
            first, second = blocks.get(names[i]), blocks.get(names[j])
            if first is None or second is None or not np.isfinite(values[i, j]):
                continue
            value = aligned_fit(first, second)
            if value is not None:
                comparison = dict(check_receptor_a=names[i], check_receptor_b=names[j],
                                  check_archived_pair_rmsd=f"{values[i,j]:.3f}",
                                  check_final_msa_pair_rmsd=f"{value:.8f}")
                break
    return summary | comparison


def historical_inventory(db):
    rows = []
    for tool, pattern in (("caretta", "*/result_matrix/rmsd.txt"), ("mtmalign", "*/pairwise_rmsd.txt")):
        for path in sorted((db.parent / "Tests" / tool).glob(pattern)):
            panel = (path.parent.parent if tool == "caretta" else path.parent).name
            names, values = matrix_rows(path, tool)
            tri = values[np.triu_indices(len(names), k=1)]
            version = "unrecorded" if tool == "caretta" else ""
            row = dict(tool=tool, panel=panel,
                       panel_scope="retired_subset" if panel.endswith("_19") else "historical_full",
                       version=version, receptors=len(names), upper_triangle_pairs=len(tri),
                       nonfinite_pairs=int(np.count_nonzero(~np.isfinite(tri))),
                       negative_finite_pairs=int(np.count_nonzero(tri[np.isfinite(tri)] < 0)),
                       zero_diagonal=bool(np.all(np.diag(values) == 0)),
                       symmetric=bool(np.allclose(values, values.T, equal_nan=True, atol=0, rtol=0)),
                       archive_path=path.relative_to(db.parent).as_posix(), sha256=canonical_sha(path))
            if tool == "caretta":
                row |= reconstruct_caretta(db, path, names, values)
            else:
                row |= mtm_log_and_core(path, names, values)
            rows.append(row)
    return rows


def numbered_sites(db, targets):
    maps = defaultdict(dict)
    for row in table(reference_root(db) / "numbered_residue_map.csv"):
        name = row["id"]
        if row["segment"] not in HELICES:
            continue
        pos = int(row["benchmark_position"])
        key = (row["segment"], row["scheme"], row["generic_number"])
        if key in maps[name] or targets[name][pos - 1] != row["aa"]:
            raise ValueError(f"Invalid numbered correspondence for {name}, {key}")
        maps[name][key] = pos
    return maps


def read_predicted_models(db, sequences):
    data = {}
    for row in table(db / "structural_inputs.csv"):
        if row["dataset_root"] not in {"conditions/active", "conditions/inactive"}:
            continue
        name, state = row["id"], row["model_state"]
        source = db / row["pdb"]
        if canonical_sha(source) != row["pdb_sha256"]:
            raise ValueError(f"Unexpected coordinate bytes for {source}")
        residues, coords, _ = read_atoms(source.read_bytes())
        expect = dict(enumerate(sequences[name], 1))
        if residues != expect or (name, state) in data:
            raise ValueError(f"Invalid model mapping for {name} {state}")
        data[name, state] = (row, coords)
    return data


def calculate_pair(row_a, row_b, sites_a, sites_b, coords_a, coords_b, scope):
    shared = sites_a.keys() & sites_b.keys()
    paired = [(key, sites_a[key], sites_b[key]) for key in sorted(shared)
              if sites_a[key] in coords_a and sites_b[key] in coords_b]
    helices = {key[0] for key, _, _ in paired}
    if not paired or helices != HELICES:
        raise ValueError(f"Missing numbered C-alpha coverage: {row_a['id']}, {row_b['id']}")
    value = rmsd_after_fit([coords_a[a] for _, a, _ in paired], [coords_b[b] for _, _, b in paired])
    labels = "\n".join(",".join((*key, str(a), str(b))) for key, a, b in paired)
    return dict(
        comparison=scope, panel=row_a["panel"], id_a=row_a["id"], id_b=row_b["id"],
        state_a=row_a["model_state"], state_b=row_b["model_state"],
        method_a=row_a["model_method"], method_b=row_b["model_method"],
        structure_a=row_a["pdb"], structure_b=row_b["pdb"],
        structure_a_sha256=row_a["pdb_sha256"], structure_b_sha256=row_b["pdb_sha256"],
        numbered_sites_a=len(sites_a), numbered_sites_b=len(sites_b),
        shared_numbered_sites=len(shared), paired_ca=len(paired), helices=len(helices),
        paired_fraction_a=f"{len(paired) / len(sites_a):.6f}",
        paired_fraction_b=f"{len(paired) / len(sites_b):.6f}",
        paired_fraction_of_shared=f"{len(paired) / len(shared):.6f}",
        correspondence_sha256=digest(labels.encode()), rmsd_angstrom=f"{value:.8f}",
    )


def experimental_mchr1(db, sites, sequences):
    name = "mchr1_human"
    root = db / "audit/phase2/state_pairs"
    rows = {r["pdb"]: r for r in table(root / "mchr1_experimental_audit.csv")}
    positions = defaultdict(dict)
    for r in table(root / "mchr1_experimental_map.csv"):
        pos = int(r["benchmark_position"])
        if sequences[name][pos - 1] != r["aa"]:
            raise ValueError(f"Experimental mapping no longer agrees with FASTA at {pos}")
        positions[r["pdb"]][pos] = (int(r["author_position"]), r["aa"])
    macromolecules = {}
    for pdb, filename in (("8WWK", "8WWK.pdb.gz"), ("8YNS", "8YNS.cif.gz")):
        path = root / "experimental" / filename
        payload = path.read_bytes()
        row = rows[pdb]
        if digest(payload) != row["raw_source_sha256"]:
            raise ValueError(f"Experimental source hash changed: {pdb}")
        lines = gzip.decompress(payload).decode("ascii").splitlines()
        if pdb == "8WWK":
            atoms = pdb_atoms((l for l in lines if len(l) > 26 and l[26] == " "), row["auth_chain"])
        else:
            atoms = [
                (int(l["auth_seq_id"]), AA.get(l["auth_comp_id"], "X"),
                 tuple(float(l[f"Cartn_{c}"]) for c in "xyz"))
                for l in cif_loop(lines, "_atom_site") if l["group_PDB"] == "ATOM"
                and l["auth_atom_id"] == "CA" and l["auth_asym_id"] == row["auth_chain"]
                and l["pdbx_PDB_model_num"] == "1" and l["label_alt_id"] in {".", "A"}
                and l["pdbx_PDB_ins_code"] in {"?", "."}
            ]
        by_author = {(number, aa): coord for number, aa, coord in atoms}
        coords = {pos: by_author[author] for pos, author in positions[pdb].items()}
        if len(coords) != int(row["ca_exact"]):
            raise ValueError(f"Experimental mapped coverage changed: {pdb}")
        meta = dict(id=name, panel="classA_002", model_state=row["state"], model_method="cryo_EM",
                    pdb=path.relative_to(db).as_posix(), pdb_sha256=row["raw_source_sha256"])
        macromolecules[pdb] = (meta, coords)
    a, x = macromolecules["8WWK"]
    b, y = macromolecules["8YNS"]
    result = calculate_pair(a, b, sites[name], sites[name], x, y, "experimental_same_receptor")
    if result["paired_ca"] != int(rows["8WWK"]["shared_numbered_tm_ca"]):
        raise ValueError("Experimental common mask does not match the Phase 2 audit")
    return result


def structural_rmsd(db, sequences):
    sites = numbered_sites(db, sequences)
    predictions = read_predicted_models(db, sequences)
    if predictions.keys() != {(name, state) for name, _ in predictions for state in STATES}:
        raise ValueError("The installed state collections are not paired")
    receptor_rows, within_state = [], []
    active_panels = defaultdict(list)
    for name, state in predictions:
        if state != "active":
            continue
        a, x = predictions[name, "active"]
        b, y = predictions[name, "inactive"]
        receptor_rows.append(calculate_pair(a, b, sites[name], sites[name], x, y, "predicted_same_receptor"))
        active_panels[a["panel"]].append(name)
    for panel, names in sorted(active_panels.items()):
        for first, second in combinations(names, 2):
            for state in STATES:
                a, x = predictions[first, state]
                b, y = predictions[second, state]
                within_state.append(calculate_pair(
                    a, b, sites[first], sites[second], x, y, "predicted_within_panel_same_state"
                ))
    receptor_rows.append(experimental_mchr1(db, sites, sequences))
    return receptor_rows, within_state


def benchmark_qc(db):
    entries = table(db / "sequences/manifest.csv")
    panels = defaultdict(list)
    for row in entries:
        panels[row["panel"]].append(row)
    sequences = {}
    topology_provenance = {r["id"]: r for r in table(db / "sequences/tmregions/topology_sources.csv")}
    for panel, rows in panels.items():
        seqs = fasta(db / "sequences/fasta" / f"{panel}.fasta")
        topology = topologies(db / "sequences/tmregions" / f"{panel}_predicted_topologies.3line")
        if list(seqs) != [r["id"] for r in rows] or list(topology) != list(seqs):
            raise ValueError(f"FASTA, manifest and topology ordering differ for {panel}")
        for r in rows:
            name, seq = r["id"], seqs[r["id"]]
            if (name in sequences or len(seq) != int(r["aa"]) or seq != topology[name][0]
                    or digest(seq.encode()) != r["sha256"]):
                raise ValueError(f"FASTA or topology sequence drift for {name}")
            if name in topology_provenance and digest(topology[name][1].encode()) != topology_provenance[name]["mask_sha256"]:
                raise ValueError(f"Installed topology mask hash differs for {name}")
            sequences[name] = seq
    with TemporaryDirectory(prefix="gpcr-phase5-") as output:
        scratch = Path(output)
        audit(db, scratch, None, db / "audit/phase2")
        records = table(scratch / "structural_manifest.csv")
    result, holds = [], []
    for panel in panels:
        rows = [r for r in records if r["panel"] == panel]
        rejected = [r for r in rows if r["decision"].startswith("hold_")]
        for row in rejected:
            holds.append({k: row[k] for k in (
                "panel", "id", "decision", "local_pdb", "receptor_chain", "ca_coverage",
                "tm_ca_coverage", "local_distance_index", "index_relationship",
            )})
        result.append(dict(
            panel=panel, receptors=len(rows), fasta_topology_exact=len(rows),
            pdb_present=sum(bool(r["local_pdb"]) for r in rows),
            exact_full_ca=sum(r["decision"] == "sequence_chain_verified_state_pending" for r in rows),
            tm_ca_complete=sum(r["tm_ca_coverage"] == "1.000000" for r in rows),
            matrix_and_index_present=sum(bool(r["local_distance_matrix"] and r["local_distance_index"]) for r in rows),
            index_matches_pdb_numbering=sum(r["index_relationship"] == "matches_chain_numbering" for r in rows),
            hold_structure=len(rejected),
        ))
    return sequences, result, holds


def save_union(path, rows):
    fields = list(dict.fromkeys(field for row in rows for field in row))
    save_csv(path, [{field: row.get(field, "") for field in fields} for row in rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    fit_self_check()
    historic = historical_inventory(args.db)
    sequences, panel_qc, holds = benchmark_qc(args.db)
    paired, within_state = structural_rmsd(args.db, sequences)
    args.output.mkdir(parents=True, exist_ok=True)
    save_union(args.output / "historical_rmsd_inventory.csv", historic)
    save_csv(args.output / "benchmark_qc.csv", panel_qc)
    save_csv(args.output / "structure_holds.csv", holds)
    save_csv(args.output / "same_receptor_rmsd.csv", paired)
    save_csv(args.output / "within_state_rmsd.csv", within_state)
    print(f"Audited {len(historic)} historical tables across {len(panel_qc)} panels, "
          f"{len(paired)} same-receptor comparisons and {len(within_state)} within-state comparisons.")
    print(Counter(row["decision"] for row in holds))


if __name__ == "__main__":
    main()
