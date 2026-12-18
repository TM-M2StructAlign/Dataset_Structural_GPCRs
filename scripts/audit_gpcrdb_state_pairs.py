"""Audit paired active/inactive GPCRdb models against the benchmark FASTA."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import gzip
import shlex
from pathlib import Path
import re
from zipfile import ZipFile

from audit_structures_phase2 import AA, csv_file, fasta, table

PACKAGE = re.compile(r"Class([AB]\d?)_([a-z0-9_]+_human)_(Active|Inactive)_(AFMS|AF)_([0-9-]+)_GPCRdb\.zip")


def read_model(archive):
    with ZipFile(archive) as download:
        files = [n for n in download.namelist() if n.endswith(".pdb")]
        if len(files) != 1 or Path(files[0]).name != files[0]:
            raise ValueError(f"Expected a single PDB in {archive.name}")
        payload = download.read(files[0]).replace(b"\r\n", b"\n")
    structures = defaultdict(dict)
    for line in payload.decode("ascii").splitlines():
        if line.startswith("ENDMDL"):
            break
        if not line.startswith("ATOM") or line[12:16].strip() != "CA":
            continue
        chain, aa = line[21], AA.get(line[17:20], "X")
        key = (int(line[22:26]), line[26].strip())
        if line[16] not in {" ", "A"}:
            continue
        if key in structures[chain] and structures[chain][key] != aa:
            raise ValueError(f"Inconsistent C-alpha residue at {archive.name} {chain} {key}")
        structures[chain][key] = aa
    return structures, sha256(payload).hexdigest()


def audit(root, target, mchr1_shared):
    base = root / "audit/phase2"
    evidence = table(target / "source_snapshots.csv")
    entries = {r["id"]: r for r in table(root / "sequences/manifest.csv")}
    original = {r["id"]: r for r in table(base / "structural_manifest.csv")}
    sequences = {p: fasta(root / "sequences/fasta" / f"{p}.fasta")
                 for p in {r["panel"] for r in entries.values()}}
    pairs = defaultdict(dict)
    report = []
    for row in evidence:
        archive = target / "downloads" / row["file"]
        parts = PACKAGE.fullmatch(archive.name)
        if parts is None or sha256(archive.read_bytes()).hexdigest() != row["zip_sha256"]:
            raise ValueError(f"Unverified acquisition: {archive.name}")
        _, entry, state_title, method, version = parts.groups()
        state = state_title.lower()
        if (row["id"], row["state"], row["method"], row["model_date"]) != (entry,state,method,version):
            raise ValueError(f"Source metadata mismatch at {archive.name}")
        panel = entries[entry]["panel"]
        reference = sequences[panel][entry]
        models, pdb_sha = read_model(archive)
        if len(models) != 1:
            raise ValueError(f"Expected one receptor chain in {archive.name}, observed {list(models)}")
        chain, atoms = next(iter(models.items()))
        indices = sorted(atoms)
        observed = "".join(atoms[i] for i in indices)
        direct = {pos for pos, ins in indices if not ins and 1 <= pos <= len(reference) and atoms[pos,ins] == reference[pos-1]}
        offsets = reference.find(observed),reference.rfind(observed)
        exact = indices == [(i,"") for i in range(1,len(reference)+1)] and observed == reference
        subseq = observed and offsets[0] >= 0 and offsets[0] == offsets[1] and indices == [(i,"") for i in range(1,len(observed)+1)]
        if exact:
            match, offset = "exact_full", 0
        elif subseq:
            match, offset = "exact_contiguous_segment", offsets[0]
        else:
            match, offset = "discrepant", ""
        differences = ";".join(f"{a}{i}{b}" for i,(a,b) in enumerate(zip(reference,observed),1) if a!=b) if len(reference)==len(observed) and not exact else ""
        item=dict(panel=panel,id=entry,state=state,method=method,model_date=version,chain=chain,
                  benchmark_aa=len(reference),ca_aa=len(atoms),exact_same_number_aa=len(direct),
                  benchmark_offset=offset,sequence_match=match,same_length_differences_benchmark_to_model=differences,
                  pdb_canonical_sha256=pdb_sha,archive=row["file"],source_url=row["source_url"])
        if state in pairs[entry]:
            raise ValueError(f"More than one GPCRdb {state} model for {entry}")
        pairs[entry][state] = item
        report.append(item)
    outcomes = []
    selected = {key for key,row in original.items() if row["decision"] in {"hold_missing_pdb","hold_sequence_coverage_or_isoform"}}
    for key in sorted(selected):
        row = original[key]
        candidates = pairs.get(key,{})
        a, i = candidates.get("active", {}), candidates.get("inactive", {})
        ready = a.get("sequence_match")==i.get("sequence_match")=="exact_full"
        experimental = key == "mchr1_human" and mchr1_shared
        if ready:
            decision = "paired_full_length_candidates_verified"
        elif experimental:
            decision = "paired_experimental_tm_candidates_verified"
        elif a and i:
            decision = "hold_sequence_or_coverage"
        else:
            decision = "hold_sources_unavailable"
        outcomes.append(dict(panel=row["panel"],id=key,original_decision=row["decision"],
                             gpcrdb_active_match=a.get("sequence_match","missing"),
                             gpcrdb_inactive_match=i.get("sequence_match","missing"),
                             experimental_active="8WWK" if experimental else "",
                             experimental_inactive="8YNS" if experimental else "",
                             experimental_shared_numbered_tm_ca=mchr1_shared if experimental else "",
                             provisional_decision=decision))
    csv_file(target/"state_model_audit.csv",list(report[0]), report)
    csv_file(target/"paired_receptor_audit.csv",list(outcomes[0]), outcomes)
    print(f"Checked {len(report)} archived models across {len(pairs)} receptors.")
    for row in outcomes:
        print(row["id"],row["gpcrdb_active_match"],row["gpcrdb_inactive_match"],row["provisional_decision"])



def cif_loop(lines, prefix):
    """Read a whitespace-delimited mmCIF loop where rows occupy one line."""
    start = next(i for i, line in enumerate(lines) if line.startswith(prefix + "."))
    fields = []
    while start < len(lines) and lines[start].startswith(prefix + "."):
        fields.append(lines[start].strip().split(".", 1)[1])
        start += 1
    while start < len(lines) and not lines[start].startswith(("#", "loop_", "_")):
        fields_at_row = shlex.split(lines[start])
        if fields_at_row:
            if len(fields_at_row) != len(fields):
                raise ValueError(f"Incomplete {prefix} row at line {start+1}")
            yield dict(zip(fields, fields_at_row))
        start += 1


def audit_mchr1(root, target):
    """Verify the receptor chain and exclude 8YNS insertions using structure metadata."""
    coords = target / "experimental"
    if not coords.is_dir():
        return
    historical = fasta(root / "sequences/fasta/classA_002.fasta")["mchr1_human"]
    proof = next(r for r in table(root / "audit/phase2/priority_sequence_verification.csv") if r["id"] == "mchr1_human")
    benchmark_shift = int(proof["benchmark_start"]) - 1
    canonical = historical[benchmark_shift:int(proof["benchmark_end"])]
    if sha256(canonical.encode()).hexdigest() != proof["gpcrdb_sequence_sha256"]:
        raise ValueError("MCHR1 sequence reconciliation changed")
    ca = {}
    active = gzip.decompress((coords / "8WWK.pdb.gz").read_bytes()).decode("ascii").splitlines()
    receptor_ref = [x for x in active if x.startswith("DBREF") and x[12] == "R" and "Q99705" in x]
    if len(receptor_ref) != 1:
        raise ValueError("8WWK receptor-chain association changed")
    start, end = int(receptor_ref[0][14:18]), int(receptor_ref[0][20:24])
    ca["8WWK"] = {
        int(x[22:26]): (int(x[22:26]), AA.get(x[17:20], "X"))
        for x in active if x.startswith("ATOM") and x[12:16].strip() == "CA" and x[21] == "R"
        and x[16] in {" ", "A"} and x[26] == " " and start <= int(x[22:26]) <= end
    }
    inactive = gzip.decompress((coords / "8YNS.cif.gz").read_bytes()).decode("ascii").splitlines()
    links = [x for x in cif_loop(inactive, "_struct_ref_seq")
             if x["pdbx_strand_id"] == "R" and x["pdbx_db_accession"] == "Q99705"]
    if len(links) != 2:
        raise ValueError("8YNS receptor reference ranges changed")
    by_author_pos = {}
    for link in links:
        a, b = int(link["pdbx_auth_seq_align_beg"]), int(link["pdbx_auth_seq_align_end"])
        x, y = int(link["db_align_beg"]), int(link["db_align_end"])
        if b-a != y-x:
            raise ValueError("Receptor reference range contains an unmodeled indel")
        by_author_pos.update((p,x+p-a+benchmark_shift) for p in range(a,b+1))
    ca["8YNS"] = {}
    for line in cif_loop(inactive, "_atom_site"):
        if (line["group_PDB"] != "ATOM" or line["auth_atom_id"] != "CA" or line["auth_asym_id"] != "R"
            or line["pdbx_PDB_model_num"] != "1" or line["label_alt_id"] not in {".","A"}):
            continue
        auth = int(line["auth_seq_id"])
        if auth in by_author_pos:
            ca["8YNS"][by_author_pos[auth]] = (auth, AA.get(line["auth_comp_id"], "X"))
    positions = {}
    with (root / "audit/phase3/numbered_residue_map.csv").open(encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):
            if row["id"] == "mchr1_human":
                positions[int(row["benchmark_position"])] = (row["segment"],row["generic_number"])
    for pdb, mapping in ca.items():
        if not mapping or any(not 1 <= p <= len(historical) or historical[p-1] != data[1] for p,data in mapping.items()):
            raise ValueError(f"Unverified receptor position in {pdb}")
    common = ca["8WWK"].keys() & ca["8YNS"].keys()
    states = {"8WWK": "active", "8YNS": "inactive"}
    header = "pdb state auth_chain benchmark_position author_position aa segment generic_number shared_position"
    with (target/"mchr1_experimental_map.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n");writer.writerow(header.split())
        for pdb, mapping in ca.items():
            for p,(auth,aa) in sorted(mapping.items()):
                seg,gn=positions.get(p,("",""))
                writer.writerow((pdb,states[pdb],"R",p,auth,aa,seg,gn,p in common))
    core = {p for p,(s,_) in positions.items() if s.startswith("TM")}
    summary=[]
    for pdb, mapping in ca.items():
        source = coords / ("8WWK.pdb.gz" if pdb=="8WWK" else "8YNS.cif.gz")
        summary.append(dict(pdb=pdb,state=states[pdb],auth_chain="R",ca_exact=len(mapping),
            numbered_tm_ca=len(core & mapping.keys()),numbered_tm_total=len(core),
            shared_numbered_tm_ca=len(core & common),raw_source_sha256=sha256(source.read_bytes()).hexdigest(),
            source_url=f"https://www.rcsb.org/structure/{pdb}"))
    csv_file(target/"mchr1_experimental_audit.csv",list(summary[0]),summary)
    print("MCHR1 experimental pair:", {key:len(value) for key,value in ca.items()},
          len(core & common),"/",len(core),"shared numbered TM C-alpha positions")
    return len(core & common)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db",type=Path)
    parser.add_argument("state_sources",type=Path)
    args=parser.parse_args()
    mchr1_shared = audit_mchr1(args.db,args.state_sources)
    audit(args.db,args.state_sources,mchr1_shared)


if __name__=="__main__":
    main()

