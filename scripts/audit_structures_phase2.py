"""Audit GPCR PDB inputs against the Phase 1 manifest (Python 3.10+)."""
import argparse
from collections import Counter, defaultdict
import csv
from difflib import SequenceMatcher
import gzip
from hashlib import sha256
import io
import math
from pathlib import Path
import re
import shutil
import statistics

AA = dict(zip(
    "ALA CYS ASP GLU PHE GLY HIS ILE LYS LEU MET ASN PRO GLN ARG SER THR VAL TRP TYR".split(),
    "ACDEFGHIKLMNPQRSTVWY",
))
DONOR_ALIASES = {"gpr65_human": "psyr_human", "gpr68_human": "ogr1_human"}
MANIFEST_FIELDS = (
    "panel id sequence_source sequence_length sequence_sha256 local_pdb model_scope model_source "
    "model_accession pdb_id pdb_date dbref_entry pdb_sha256 chains receptor_chain chain_mapping "
    "chain_declared_length chain_ca mapped_ca ca_coverage unmapped_benchmark_ranges "
    "tm_source tm_residues mapped_tm_ca tm_ca_coverage mean_ca_plddt mean_tm_ca_plddt "
    "local_pae local_distance_matrix local_distance_index index_relationship "
    "gpcrdb_model_id gpcrdb_reported_model_states local_model_state state_evidence decision"
).split()


def table(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def fasta(path):
    entries = {}
    for block in path.read_text(encoding="ascii").split(">")[1:]:
        header, *lines = block.splitlines()
        name = header.split()[0]
        sequence = "".join(lines)
        if name in entries or not re.fullmatch(r"[ACDEFGHIKLMNPQRSTVWY]+", sequence):
            raise ValueError(f"Invalid FASTA entry {name} in {path}")
        entries[name] = sequence
    return entries


def topologies(path):
    if not path.exists():
        return {}
    lines = path.read_text(encoding="ascii").splitlines()
    if len(lines) % 3:
        raise ValueError(f"Invalid topology record count: {path}")
    result = {}
    for header, sequence, symbols in zip(lines[::3], lines[1::3], lines[2::3]):
        name = header.removeprefix(">").split()[0]
        if not header.startswith(">") or name in result or len(sequence) != len(symbols):
            raise ValueError(f"Invalid topology for {name} in {path}")
        result[name] = (sequence, symbols)
    return result


def parse_pdb(path):
    payload = path.read_bytes()
    title, declared, atoms, dbref = [], defaultdict(list), defaultdict(dict), {}
    date = ""
    modeled = False
    for line in payload.decode("ascii", errors="replace").splitlines():
        tag = line[:6].strip()
        if tag == "MODEL":
            if modeled:
                break
            modeled = True
        elif tag == "ENDMDL":
            break
        elif tag == "HEADER":
            date = line[50:59].strip()
        elif tag == "TITLE":
            title.append(line[10:].strip())
        elif tag == "DBREF" and line[26:32].strip() == "UNP":
            dbref[line[12]] = (line[33:41].strip(), line[42:54].strip())
        elif tag == "SEQRES":
            declared[line[11]].extend(AA.get(code, "X") for code in line[19:70].split())
        elif tag == "ATOM" and line[12:16].strip() == "CA":
            chain = line[21]
            number, insertion = int(line[22:26]), line[26].strip()
            residue = AA.get(line[17:20], "X")
            score = (float(line[54:60]), line[16] == " ", line[16] == "A")
            if (number, insertion) not in atoms[chain] or score > atoms[chain][number, insertion][2]:
                atoms[chain][number, insertion] = (residue, float(line[60:66]), score)
    description = " ".join(title)
    method = "AlphaFoldDB_header" if "ALPHAFOLD" in description.upper() else "unverified_PDB_source"
    experiment = next((line.split("SOURCE PDB:", 1)[1].strip()
                       for line in payload[:2000].decode("ascii", errors="replace").splitlines()
                       if line.startswith("REMARK") and "SOURCE PDB:" in line), "")
    if re.fullmatch(r"[0-9][A-Z0-9]{3}", experiment):
        method = "RCSB_chain_extract"
        extracted_accession = re.search(r"\bUNIPROT ([A-Z0-9]+(?:-\d+)?)\b", description)
    else:
        extracted_accession = None
    accession_match = re.search(r"\(([A-Z0-9]{6,10}(?:-\d+)?)\)\s*$", description)
    accession = accession_match.group(1) if accession_match and method == "AlphaFoldDB_header" else ""
    return method, accession or (extracted_accession.group(1) if extracted_accession else ""), experiment, dbref, date, sha256(payload.replace(b"\r\n", b"\n")).hexdigest(), declared, atoms


def map_chain(sequence, declared, atoms):
    """Emit exact correspondences only. Anchor maps are diagnostic coverage lower bounds."""
    keys = list(atoms)
    observed = "".join(atoms[key][0] for key in keys)
    modeled = "".join(declared)
    complete_numbering = bool(modeled) and all(not ins and 1 <= n <= len(modeled)
                                                and modeled[n - 1] == atoms[n, ins][0] for n, ins in keys)
    if complete_numbering and modeled == sequence:
        return "declared_exact", {n: (n, ins) for n, ins in keys}
    if complete_numbering and modeled and sequence.find(modeled) == sequence.rfind(modeled) and modeled in sequence:
        offset = sequence.index(modeled)
        return "declared_unique_subsequence", {n + offset: (n, ins) for n, ins in keys}
    if observed and sequence.find(observed) == sequence.rfind(observed) and observed in sequence:
        offset = sequence.index(observed)
        return "ca_unique_contiguous" if observed != sequence else "ca_exact", {
            offset + p: key for p, key in enumerate(keys, 1)
        }
    mapping = {}
    for start, other, length in SequenceMatcher(None, sequence, observed, autojunk=False).get_matching_blocks():
        block = sequence[start:start + length]
        if length >= 12 and sequence.find(block) == sequence.rfind(block) and observed.find(block) == observed.rfind(block) and "X" not in block:
            mapping.update((start + j + 1, keys[other + j]) for j in range(length))
    return ("diagnostic_exact_anchors" if mapping else "unmapped"), mapping


def spans(positions):
    result = []
    for pos in positions:
        if result and pos == result[-1][-1] + 1:
            result[-1][-1] = pos
        else:
            result.append([pos, pos])
    return ";".join(str(a) if a == b else f"{a}-{b}" for a, b in result)


def csv_file(path, fields, records):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def model_refs(path):
    result = defaultdict(set)
    with path.open(encoding="utf-8", newline="") as handle:
        for entry, _, _, _, state, *_ in csv.reader(handle, delimiter="\t"):
            result[entry].add(state)
    return result


def inspect_model(row, path, sequence, tm_positions, map_writer):
    source, title_accession, pdb_id, dbrefs, date, digest, declared, atoms = parse_pdb(path)
    ranks = {}
    for chain, residues in atoms.items():
        method, mapping = map_chain(sequence, declared.get(chain, []), residues)
        exact = method in {"declared_exact", "ca_exact"}
        ranks[chain] = (exact, len(mapping), method, mapping)
    fields = dict(model_source=source, pdb_id=pdb_id, pdb_date=date, pdb_sha256=digest,
                  chains=";".join(chain.strip() or "_" for chain in ranks), local_model_state="unknown",
                  state_evidence="No state annotation linked to these coordinate bytes")
    if not ranks:
        return fields | dict(chain_mapping="no_ca", decision="hold_unmapped_chain")
    best = max(rank[:2] for rank in ranks.values())
    winners = [chain for chain, rank in ranks.items() if rank[:2] == best]
    if len(winners) != 1 or best[1] == 0:
        return fields | dict(chain_mapping="ambiguous" if best[1] else "unmapped", decision="hold_unmapped_chain")
    chain = winners[0]
    _, _, method, mapping = ranks[chain]
    residues = atoms[chain]
    accession, entry_name = dbrefs.get(chain, ("", ""))
    accession = accession or title_accession
    for pos, key in sorted(mapping.items()):
        residue = residues[key][0]
        if residue != sequence[pos - 1]:
            raise ValueError(f"Residue mismatch recording {row['id']} position {pos}")
        map_writer.writerow([row["panel"], row["id"], pos, residue, chain.strip() or "_", key[0], key[1], method])
    tm_mapped = sorted(tm_positions.intersection(mapping))
    decision = ("hold_sequence_coverage_or_isoform" if len(mapping) != len(sequence) or not best[0]
                else "hold_model_accession_check" if title_accession and accession != title_accession
                else "sequence_chain_verified_state_pending")
    b_factor = source == "AlphaFoldDB_header"
    return fields | dict(model_accession=accession, dbref_entry=entry_name, receptor_chain=chain.strip() or "_",
                         chain_mapping=method, chain_declared_length=len(declared.get(chain, [])),
                         chain_ca=len(residues), mapped_ca=len(mapping), ca_coverage=f"{len(mapping)/len(sequence):.6f}",
                         unmapped_benchmark_ranges=spans(i for i in range(1, len(sequence)+1) if i not in mapping),
                         mapped_tm_ca=len(tm_mapped) if tm_positions else "",
                         tm_ca_coverage=f"{len(tm_mapped)/len(tm_positions):.6f}" if tm_positions else "",
                         mean_ca_plddt=(f"{statistics.mean(residues[k][1] for k in mapping.values()):.3f}"
                                       if mapping and b_factor else ""),
                         mean_tm_ca_plddt=(f"{statistics.mean(residues[mapping[i]][1] for i in tm_mapped):.3f}"
                                          if tm_mapped and b_factor else ""), decision=decision,
                         _pdb_numbers=[key[0] for key in residues])


def geometry_pilot(db, audit_dir, output):
    """Compare a local ADRB2 prediction to same-receptor active/inactive controls."""
    anchors = defaultdict(dict)
    positions = {131: "ARG", 268: "GLU", 272: "LEU", 326: "TYR"}
    for row in table(audit_dir / "adrb2_reference_ca.csv"):
        pos = int(row["residue"])
        if row["aa3"] != positions[pos] or row["chain"] != {"2RH1": "A", "3SN6": "R"}[row["pdb"]]:
            raise ValueError("ADRB2 reference C-alpha position or chain does not match metadata")
        anchors[row["pdb"]][pos] = tuple(float(row[axis]) for axis in ("x", "y", "z"))
    model = db / "alphafold_pdb" / "classA_001" / "adrb2_human.pdb"
    for line in model.read_text(encoding="ascii").splitlines():
        if line.startswith("ATOM") and line[12:16].strip() == "CA" and line[21] == "A":
            pos = int(line[22:26])
            if pos in positions:
                if line[17:20] != positions[pos] or line[26].strip():
                    raise ValueError("Unexpected ADRB2 residue identity in prediction")
                anchors["local"][pos] = tuple(float(line[i:i+8]) for i in (30, 38, 46))
    assessments = []
    scores = dict(near_inactive=0, near_active=0)
    for first, second in ((131, 268), (131, 272), (326, 268), (326, 272)):
        observed, inactive, active = [math.dist(anchors[m][first], anchors[m][second])
                                      for m in ("local", "2RH1", "3SN6")]
        scores["near_inactive"] += (observed - inactive) ** 2
        scores["near_active"] += (observed - active) ** 2
        assessments.append(dict(position_1=first, position_2=second, local_angstrom=f"{observed:.3f}",
                                inactive_2rh1_angstrom=f"{inactive:.3f}", active_3sn6_angstrom=f"{active:.3f}"))
    csv_file(output / "adrb2_state_pilot.csv", list(assessments[0]), assessments)
    rms_inactive, rms_active = (math.sqrt(value / len(assessments)) for value in scores.values())
    print(f"ADRB2 geometric distance-profile RMSE: inactive={rms_inactive:.3f} A; active={rms_active:.3f} A")
    return f"Exploratory ADRB2 distance-profile RMSE: inactive 2RH1 {rms_inactive:.3f} A; active 3SN6 {rms_active:.3f} A"


def donor_model(donor, panel, entry):
    if donor:
        for path in (donor / panel / f"{entry}.pdb", donor / f"{DONOR_ALIASES.get(entry, entry)}.pdb"):
            if path.is_file():
                return path
    return None


def audit(db, output, donor, evidence):
    output.mkdir(parents=True, exist_ok=True)
    phase1 = db / "audit" / "phase1"
    annotations = {row["id"]: row for row in table(evidence / "experimental_evidence.csv")}
    adrb2_note = geometry_pilot(db, evidence, output)
    records = table(db / "sequences" / "manifest.csv")
    groups = dict.fromkeys(row["panel"] for row in records)
    sequences = {p: fasta(db / "sequences" / "fasta" / f"{p}.fasta") for p in groups}
    topology = {p: topologies(db / "sequences" / "tmregions" / f"{p}_predicted_topologies.3line") for p in groups}
    topology_sources = db / "sequences/tmregions/topology_sources.csv"
    installed_topology = {r["id"]: r for r in table(topology_sources)} if topology_sources.is_file() else {}
    structural_inputs = db / "structural_inputs.csv"
    installed_models = {r["id"]: r for r in table(structural_inputs) if r["dataset_root"] == "."} if structural_inputs.is_file() else {}
    gpcrdb_states = model_refs(phase1 / "models.tsv")
    phase1_ids = {r["id"]: r for r in table(phase1 / "manifest.csv")}
    seen = set()
    final = []
    changes = []
    with (output / "residue_map.csv.gz").open("wb") as fileobj:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fileobj, mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as mapped:
                writer = csv.writer(mapped, lineterminator="\n")
                writer.writerow("panel id sequence_position aa pdb_chain pdb_resseq insertion mapping_method".split())
                for row in records:
                    panel, entry = row["panel"], row["id"]
                    sequence = sequences[panel][entry]
                    if entry in seen or int(row["aa"]) != len(sequence) or row["sha256"] != sha256(sequence.encode()).hexdigest():
                        raise ValueError(f"Manifest does not match FASTA for {entry}")
                    seen.add(entry)
                    result = dict(panel=panel, id=entry, sequence_source=row["source"],
                                  sequence_length=len(sequence), sequence_sha256=row["sha256"])
                    tm_sequence, tm_symbols = topology[panel].get(entry, ("", ""))
                    tm_positions = set()
                    tm_status = "absent"
                    if tm_sequence == sequence:
                        tm_positions = {i for i, value in enumerate(tm_symbols, 1) if value == "M"}
                        installed = installed_topology.get(entry)
                        if installed and sha256(tm_symbols.encode()).hexdigest() == installed["mask_sha256"]:
                            tm_status = installed["source"]
                        else:
                            tm_status = "historical_DeepTMHMM_exact_sequence" if row["source"] == "historical" else "unverified_topology_source"
                    elif tm_sequence:
                        tm_status = "topology_sequence_mismatch"
                    result.update(tm_source=tm_status, tm_residues=len(tm_positions) if tm_positions else "")
                    model_id = entry if entry in gpcrdb_states else phase1_ids[entry]["model_id"]
                    result.update(gpcrdb_model_id=model_id, gpcrdb_reported_model_states=";".join(sorted(gpcrdb_states.get(model_id, []))))
                    model = db / "alphafold_pdb" / panel / f"{entry}.pdb"
                    if model.is_file():
                        result.update(local_pdb=model.relative_to(db).as_posix(), model_scope="existing")
                    elif (source := donor_model(donor, panel, entry)) is not None:
                        dest = output / "candidate_models" / panel / f"{entry}.pdb"
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        if dest.resolve() != source.resolve():
                            shutil.copyfile(source, dest)
                        model = dest
                        result.update(local_pdb=dest.relative_to(output).as_posix(), model_scope="staged_candidate")
                    if model.is_file():
                        result.update(inspect_model(row, model, sequence, tm_positions, writer))
                        installed = installed_models.get(entry)
                        if installed and installed["pdb_sha256"] == result["pdb_sha256"]:
                            result["model_source"] = installed["model_source"]
                            result["pdb_date"] = installed["model_date"]
                            if installed["model_state"] != "unassigned":
                                result["local_model_state"] = "predicted_" + installed["model_state"]
                            result["state_evidence"] = installed["model_url"]
                        annotation = annotations.get(entry)
                        if annotation and all(result.get(key) == annotation[key] for key in ("pdb_sha256", "pdb_id", "receptor_chain", "model_accession")):
                            result.update(local_model_state=annotation["state"], state_evidence=annotation["evidence"])
                        if entry == "adrb2_human" and result["chain_mapping"] == "declared_exact":
                            result["state_evidence"] = adrb2_note
                    else:
                        result.update(model_scope="absent", local_model_state="not_assessed", decision="hold_missing_pdb",
                                      state_evidence="No local coordinates available")
                    pae = db / "alphafold_json" / panel / f"{entry}.json"
                    distance = db / "distances" / panel / f"{entry}_D.csv"
                    idx = db / "distances" / panel / f"{entry}_idx.csv"
                    numbers = result.pop("_pdb_numbers", None)
                    result.update(local_pae=pae.relative_to(db).as_posix() if pae.is_file() else "",
                                  local_distance_matrix=distance.relative_to(db).as_posix() if distance.is_file() else "",
                                  local_distance_index=idx.relative_to(db).as_posix() if idx.is_file() else "")
                    if idx.is_file():
                        values = [int(v) for v in idx.read_text().split()]
                        result["index_relationship"] = ("matches_chain_numbering" if values == numbers
                                                        else "differs_from_chain_numbering" if numbers is not None
                                                        else "coordinates_unavailable")
                    if result["model_scope"] != "existing" or result["decision"] != "sequence_chain_verified_state_pending" or result.get("index_relationship") == "differs_from_chain_numbering":
                        changes.append(dict(panel=panel, id=entry, reason=result["decision"],
                                            scope=result["model_scope"], distance_index=result.get("index_relationship", ""),
                                            action=("Acquire or resolve receptor coordinates before creating derivatives"
                                                    if result["model_scope"] == "absent" else
                                                    "Compute derivatives after sequence and state acceptance"
                                                    if result["model_scope"] == "staged_candidate" else
                                                    "Regenerate affected maps, distances, weights and structural alignments if the accepted input changes")))
                    final.append(result)
    actual_entries = {x for entries in sequences.values() for x in entries}
    if seen != actual_entries or len(records) != sum(map(len, sequences.values())):
        raise ValueError("Membership differs between FASTA and sequence manifest")
    csv_file(output / "structural_manifest.csv", MANIFEST_FIELDS, final)
    summary = []
    for panel in groups:
        subset = [r for r in final if r["panel"] == panel]
        decisions = Counter(r["decision"] for r in subset)
        summary.append(dict(panel=panel, receptors=len(subset),
                            existing=sum(r["model_scope"] == "existing" for r in subset),
                            staged=sum(r["model_scope"] == "staged_candidate" for r in subset),
                            missing=decisions["hold_missing_pdb"],
                            sequence_chain_verified=decisions["sequence_chain_verified_state_pending"],
                            other_chain_or_coverage_holds=len(subset) - decisions["hold_missing_pdb"] - decisions["sequence_chain_verified_state_pending"],
                            with_tm_coverage=sum(bool(r.get("tm_ca_coverage")) for r in subset),
                            with_validated_state=sum(r["local_model_state"] in {"active","inactive","intermediate"} for r in subset)))
    csv_file(output / "panel_audit.csv", list(summary[0]), summary)
    csv_file(output / "derivatives_pending.csv", ["panel","id","reason","scope","distance_index","action"], changes)
    print(f"{len(final)} receptors, {len(summary)} panels")
    print(Counter(r["model_scope"] for r in final))
    print(Counter(r["decision"] for r in final))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path, help="Data directory with the Phase 1 manifest")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--donor-pdb", type=Path, help="Local AlphaFold source or the archived candidate_models path")
    parser.add_argument("--evidence-dir", type=Path, help="Curated reference CSV directory (default: <data-root>/audit/phase2)")
    args = parser.parse_args()
    db = args.db.resolve()
    audit(db, args.output.resolve(), args.donor_pdb.resolve() if args.donor_pdb else None,
          args.evidence_dir.resolve() if args.evidence_dir else db / "audit" / "phase2")


if __name__ == "__main__":
    main()

