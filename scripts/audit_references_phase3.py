"""Build GPCRdb numbered reference views from archived residue-table exports."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from dataset_paths import reference_root

XML = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
TM = tuple(f"TM{i}" for i in range(1, 8))
SEGMENTS = TM + ("H8",)
CELL = re.compile(r"([A-Z])(\d+)")
NUMBER = re.compile(r"(?:[1-8]\.\d+)?([1-8])x(\d{2})(\d*)")
AA = set("ACDEFGHIKLMNPQRSTVWY")


def get_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_rows(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def fasta(path):
    result = {}
    for text in path.read_text(encoding="ascii").split(">")[1:]:
        header, *body = text.splitlines()
        key = header.split()[0]
        if key in result:
            raise ValueError(f"Duplicate FASTA identifier {key} in {path}")
        result[key] = "".join(body).upper().replace(".", "-")
    return result


def topology(path):
    if not path.is_file():
        return {}
    lines = path.read_text(encoding="ascii").splitlines()
    if len(lines) % 3:
        raise ValueError(f"Invalid topology at {path}")
    result = {}
    for header, seq, pattern in zip(lines[::3], lines[1::3], lines[2::3]):
        key = header.removeprefix(">").split()[0]
        if not header.startswith(">") or len(seq) != len(pattern) or key in result:
            raise ValueError(f"Invalid topology for {header} at {path}")
        result[key] = (seq, pattern)
    return result


def column_index(ref):
    index = 0
    for char in ref:
        if char.isdigit():
            break
        index = 26 * index + ord(char) - ord("A") + 1
    return index


def workbook_rows(path):
    with ZipFile(path) as book:
        strings_root = ET.fromstring(book.read("xl/sharedStrings.xml"))
        strings = ["".join(t.text or "" for t in si.findall(".//s:t", XML)) for si in strings_root]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    for row in sheet.findall(".//s:row", XML):
        data = {}
        for cell in row:
            if cell.find("s:f", XML) is not None:
                raise ValueError(f"Unexpected formula in source {path}")
            value = cell.findtext("s:v", default="", namespaces=XML)
            value = strings[int(value)] if cell.get("t") == "s" and value else value
            if value.strip():
                data[column_index(cell.attrib["r"])] = value.strip()
        yield int(row.attrib["r"]), data


def source_numbered(sources):
    labels = defaultdict(list)
    columns_by_batch = defaultdict(list)
    snapshots = get_rows(sources / "source_snapshots.csv")
    for row in get_rows(sources / "source_columns.csv"):
        columns_by_batch[row["batch"]].append(row)
    for snapshot in snapshots:
        batch = snapshot["batch"]
        file = sources / snapshot["file"]
        if sha256(file.read_bytes()).hexdigest() != snapshot["sha256"]:
            raise ValueError(f"Source hash mismatch: {file}")
        book = workbook_rows(file)
        _, labels_row = next(book)
        scheme = snapshot["native_scheme"]
        if labels_row[1] != "GPCRdb(A)":
            raise ValueError(f"Unexpected GPCRdb(A) column in {file}")
        native = next((i for i, value in labels_row.items() if value == f"GPCRdb({scheme})"), None)
        roster = columns_by_batch[batch]
        fst = 2 if scheme == "A" else 3
        if native is None or len(roster) != int(snapshot["receptor_count"]) or len(labels_row) != fst - 1 + len(roster):
            raise ValueError(f"Unmatched source columns for {batch}")
        entries = {}
        for row in roster:
            col = fst - 1 + int(row["receptor_column"])
            if row["benchmark_id"] in labels or col in entries:
                raise ValueError(f"Repeated receptor mapping at {batch}")
            entries[col] = (row["benchmark_id"], row["gpcrdb_id"])
            labels[row["benchmark_id"]] = []
        segment = None
        for line, row in book:
            if len(row) == 1 and 1 in row and not NUMBER.fullmatch(row[1]):
                segment = row[1]
                continue
            if segment not in SEGMENTS:
                continue
            label = row.get(native, "")
            number = NUMBER.fullmatch(label)
            if number is None:
                continue
            for col, (entry, official) in entries.items():
                cell = CELL.fullmatch(row.get(col, ""))
                if cell:
                    labels[entry].append((segment, label, int(cell[2]), cell[1], scheme, batch, line, col, official))
    return labels


def generic_key(key):
    segment, label = key
    item = NUMBER.fullmatch(label)
    return SEGMENTS.index(segment), int(item[2]), int(item[3] or 0), label


def position_records(entry, sequence, raw, offset_proof):
    offset = 0
    if entry in offset_proof:
        proof = offset_proof[entry]
        start, end = int(proof["benchmark_start"]), int(proof["benchmark_end"])
        if sha256(sequence[start - 1:end].encode()).hexdigest() != proof["gpcrdb_sequence_sha256"]:
            raise ValueError(f"Sequence no longer matches the curated offset proof for {entry}")
        offset = start - 1
    matches, mismatches, seen_pos = {}, [], set()
    for seg, label, src_pos, letter, scheme, batch, line, col, official in raw:
        pos = src_pos + offset
        if pos < 1 or pos > len(sequence) or sequence[pos - 1] != letter or letter not in AA:
            mismatches.append((entry, src_pos, pos, letter, sequence[pos-1] if 0 < pos <= len(sequence) else "", batch, line, col))
            continue
        key = (seg, label)
        if key in matches or pos in seen_pos:
            raise ValueError(f"Conflicting number or receptor position at {entry} {seg} {label}")
        matches[key] = (pos, letter, src_pos, scheme, batch, line, col, official)
        seen_pos.add(pos)
    if mismatches:
        return {}, mismatches, "held_source_sequence_mismatch"
    if not matches:
        return {}, [], "held_no_numbered_positions"
    return matches, [], "verified_offset" if offset else "verified_positions"


def history_mapping(alignment, sequence):
    if alignment is None:
        return {}, "absent"
    if alignment.replace("-", "") != sequence:
        return {}, "ungapped_sequence_mismatch"
    mapping, pos = {}, 0
    for col, aa in enumerate(alignment, 1):
        if aa != "-":
            pos += 1
            mapping[pos] = col
    return mapping, "exact_ungapped_sequence"


def write_views(destination, panels, by_receptor):
    files = []
    for label, supported in (("tm1_tm7", set(TM)), ("tm1_tm7_h8", set(SEGMENTS))):
        folder = destination / label
        folder.mkdir(parents=True, exist_ok=True)
        for panel, ids in panels.items():
            cols = sorted({key for entry in ids for key in by_receptor[entry] if key[0] in supported}, key=generic_key)
            col_ids = {key: pos for pos, key in enumerate(cols, 1)}
            target = []
            used = []
            for entry in ids:
                sites = by_receptor[entry]
                seq = "".join(sites[k][1] if k in sites else "-" for k in cols)
                if set(seq) - {"-"}:
                    target.extend((f">{entry}\n", seq + "\n"))
                    used.append(entry)
            if not cols:
                continue
            (folder / f"{panel}.fasta").write_text("".join(target), encoding="ascii", newline="\n")
            write_rows(folder / f"{panel}.columns.csv", "reference_column segment generic_number",
                       ((i, s, g) for (s,g),i in col_ids.items()))
            files.append((panel, label, len(cols), len(used)))
    return files


def audit(db, output, sources):
    output.mkdir(parents=True, exist_ok=True)
    rows = get_rows(db / "sequences/manifest.csv")
    panels = defaultdict(list)
    for row in rows:
        panels[row["panel"]].append(row["id"])
    sequences = {p: fasta(db / "sequences/fasta" / f"{p}.fasta") for p in panels}
    historic = {}
    for panel in panels:
        path = reference_root(db) / f"{panel}.fasta"
        historic[panel] = fasta(path) if path.is_file() else {}
        if len({len(seq) for seq in historic[panel].values()}) > 1:
            raise ValueError(f"Historical alignment is not rectangular: {panel}")
    historical_panels = {row["panel"] for row in rows if row["source"] == "historical"}
    historical_tm = {p: topology(db/"sequences/tmregions"/f"{p}_predicted_topologies.3line")
                     for p in historical_panels}
    extra_tm = topology(sources / "supplemental_deeptmhmm.3line")
    raw = source_numbered(sources)
    priority = db / "audit/phase2/priority_sequence_verification.csv"
    offsets = {r["id"]:r for r in get_rows(priority) if int(r["benchmark_start"]) != 1} if priority.is_file() else {}
    flagged = {r["id"] for r in get_rows(db/"audit/phase2/sequence_discrepancies.csv")}
    controls = defaultdict(list)
    for evidence in get_rows(sources/"gpcrdb_segment_controls.csv"):
        controls[evidence["id"]].append(evidence)
    if set(raw) != {r["id"] for r in rows}:
        raise ValueError("Official receptor columns differ from the Phase 1 manifest")
    per_receptor, audit_rows, mapping_rows, discrep, controls_rows = {}, [], [], [], []
    details = {}
    topology_agreement = []
    for row in rows:
        name, panel = row["id"], row["panel"]
        seq = sequences[panel][name]
        if len(seq) != int(row["aa"]) or sha256(seq.encode()).hexdigest() != row["sha256"]:
            raise ValueError(f"FASTA changed for {name}")
        sites, excluded, map_state = position_records(name, seq, raw[name], offsets)
        per_receptor[name] = sites
        discrep.extend(excluded)
        historical_col, old_status = history_mapping(historic[panel].get(name), seq)
        topo = historical_tm.get(panel, {}).get(name)
        tm_source = "historical" if topo else "supplemental_exact_match" if name in extra_tm else "absent"
        topo = topo or extra_tm.get(name)
        if topo and topo[0] != seq:
            tm_source, topo = "held_sequence_mismatch", None
        tm_mask = {i for i, ch in enumerate(topo[1], 1) if ch == "M"} if topo else set()
        core = {v[0] for k, v in sites.items() if k[0] in TM}
        exact_h8 = sum(key[0] == "H8" for key in sites)
        overlap = len(core & tm_mask)
        status = "structural_sequence_review" if name in flagged else "benchmark_sequence"
        audit_rows.append((panel,name,status,len(seq),map_state,len(core),exact_h8,old_status,tm_source,
                           len(tm_mask) if topo else "",overlap if topo and core else "",
                           f"{overlap/len(core):.6f}" if topo and core else ""))
        details[name] = (panel, old_status, tm_source, map_state)
        for (seg, gn), (pos, aa, source_pos, scheme, batch, source_row, source_col, official) in sorted(sites.items(),key=lambda x:generic_key(x[0])):
            mapping_rows.append((panel,name,official,source_pos,pos,aa,seg,scheme,gn,batch,source_row,source_col,
                                 historical_col.get(pos,""),topo[1][pos-1] if topo else "",status))
        control_full_tm = set()
        for record in controls[name]:
            shift = int(offsets.get(name, {}).get("benchmark_start", 1)) - 1
            srclen = int(record["source_aa"])
            verified = sha256(seq[shift:shift + srclen].encode()).hexdigest() == record["source_sequence_sha256"]
            seg = record["segment"]
            start, end = int(record["start"]) + shift, int(record["end"]) + shift
            expected = set(range(start,end+1)) if verified and end <= len(seq) else set()
            observed = expected & tm_mask if topo else set()
            numbered = {r[0] for key,r in sites.items() if key[0]==seg}
            if seg in TM:
                control_full_tm.update(expected)
            controls_rows.append((panel,name,seg,start,end,verified,len(expected),len(numbered),
                                  len(numbered - expected) if expected else "",tm_source,
                                  len(observed) if topo and expected and seg in TM else "",
                                  f"{len(observed)/len(expected):.6f}" if topo and expected and seg in TM else "",
                                  record["source_url"]))
        if controls[name]:
            tm_agreement = control_full_tm & tm_mask
            tm_union = control_full_tm | tm_mask
            topology_agreement.append((panel,name,len(control_full_tm),len(tm_mask) if topo else "",
                                       len(tm_agreement) if topo else "",
                                       f"{len(tm_agreement)/len(tm_union):.6f}" if topo and control_full_tm else ""))
    write_rows(output / "topology_full_tm_agreement.csv",
               "panel id gpcrdb_tm_aa deeptmhmm_m_aa intersection_aa jaccard",topology_agreement)
    mask_index = write_views(output, panels, per_receptor)
    write_rows(output / "reference_views.csv", "panel mask columns receptors", mask_index)
    write_rows(output / "receptor_audit.csv",
               "panel id sequence_status aa map_status numbered_tm_aa numbered_h8_aa historical_msa_status deeptmhmm_source deeptmhmm_m_aa numbered_tm_in_deeptmhmm_m numbered_tm_overlap_fraction",audit_rows)
    write_rows(output / "numbered_residue_map.csv",
               "panel id gpcrdb_id gpcrdb_position benchmark_position aa segment scheme generic_number source_batch source_row source_column historical_msa_column deeptmhmm_label sequence_status",mapping_rows)
    write_rows(output / "source_sequence_mismatches.csv","id source_position benchmark_position source_aa benchmark_aa source_batch source_row source_column",discrep)
    write_rows(output / "topology_controls.csv",
               "panel id segment gpcrdb_start gpcrdb_end source_sequence_verified gpcrdb_segment_aa gpcrdb_numbered_aa numbered_outside_full_segment deeptmhmm_source segment_in_deeptmhmm_m segment_overlap_fraction source_url",controls_rows)
    groups = []
    for panel, entries in panels.items():
        states = [details[key] for key in entries]
        groups.append((panel,len(entries),sum(bool(per_receptor[key]) for key in entries),
                       sum(x[1]=="exact_ungapped_sequence" for x in states),
                       sum(x[2] in {"historical","supplemental_exact_match"} for x in states),
                       sum(any(seg=="H8" for seg,_ in per_receptor[key]) for key in entries)))
    write_rows(output / "panel_audit.csv","panel receptors numbered_receptors historically_exact_msa_receptors deeptmhmm_receptors numbered_h8_receptors",groups)
    print(f"{len(rows)} receptors, {len(mapping_rows)} mapped numbered positions, {len(mask_index)} FASTA views.")
    for i in (4,7,8):
        print(Counter(r[i] for r in audit_rows))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db",type=Path)
    parser.add_argument("--sources",type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    audit(args.db,args.output,args.sources or args.db/"audit/phase3/sources")


if __name__ == "__main__":
    main()

