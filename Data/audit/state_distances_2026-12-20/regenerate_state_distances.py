#!/usr/bin/env python3
"""Materialize Transept's matched-state full-sequence input roots.

Requires NumPy. Coordinates must already be recovered with materialize_states.py
using the published candidate manifest. Refuses to replace any nonempty output
directory. Historical Data/ remains read-only. Model states are source labels.
"""
import argparse
import csv
import hashlib
import math
import re
import shutil
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np

AA = dict(zip("ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL".split(),
              "ARNDCQEGHILKMFPSTWYV"))
STATES = ("active", "inactive")
CUTOFF = 50.0

def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()

def sha_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, records):
    assert records
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader(); w.writerows(records)

def safe(value):
    if not re.fullmatch(r"[A-Za-z0-9_]+", value):
        raise ValueError(f"Unsafe identifier: {value}")
    return value

def fasta(path):
    result={}; name=None
    for line in path.read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if not line: continue
        if line.startswith(">"):
            name=line[1:].split("|")[0].strip().split()[0]
            if name in result: raise ValueError(f"Duplicate FASTA id {name}: {path}")
            result[name]=""
        elif name is not None: result[name]+=line.upper()
        else: raise ValueError(f"Invalid FASTA {path}")
    return result

def topology(path):
    lines=[line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines)%3: raise ValueError(f"Invalid 3line {path}")
    result={}
    for header,seq,tm in zip(lines[::3],lines[1::3],lines[2::3]):
        if not header.startswith(">"): raise ValueError(f"Invalid topology header {header}")
        name=header[1:].split("|")[0].strip()
        if name in result or len(seq)!=len(tm): raise ValueError(f"Invalid topology {name} {path}")
        result[name]=(header,seq.upper(),tm)
    return result

def read_ca(path, expected_hash, chain, seq):
    raw=path.read_bytes()
    if sha_bytes(raw)!=expected_hash: raise ValueError(f"PDB SHA-256 mismatch: {path}")
    idx=[]; letters=[]; coords=[]; seen=set()
    for l in raw.decode("ascii").splitlines():
        if not l.startswith("ATOM  ") or l[21]!=chain or l[12:16].strip()!="CA": continue
        if l[16] not in " A": continue
        if l[26]!=" ": raise ValueError(f"Insertion code in {path}")
        number=int(l[22:26])
        if number in seen: raise ValueError(f"Duplicated CA {number} in {path}")
        seen.add(number);idx.append(number);letters.append(AA.get(l[17:20],"X"))
        coords.append([float(l[k:k+8]) for k in (30,38,46)])
    if idx!=list(range(1,len(seq)+1)) or "".join(letters)!=seq:
        raise ValueError(f"Non-exact full sequence/numbering in {path}")
    a=np.array(coords,dtype=np.float64)
    if not np.isfinite(a).all(): raise ValueError(f"Nonfinite coordinates in {path}")
    return a, np.asarray(idx,dtype=np.int32)

def generate(job):
    row,seq,header,tm,source,destination=job
    state,panel,name=row["state"],row["panel"],row["id"]
    rel_pdb=Path(state,"alphafold_pdb",panel,f"{name}.pdb")
    src=source/rel_pdb; pdb=destination/rel_pdb
    coords,idx=read_ca(src,row["pdb_sha256"],row["chain"],seq)
    pdb.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,pdb)
    drel=Path(state,"distances",panel,f"{name}_D.csv")
    irel=Path(state,"distances",panel,f"{name}_idx.csv")
    dp=destination/drel;ip=destination/irel;dp.parent.mkdir(parents=True,exist_ok=True)
    # Double-precision C-alpha Euclidean distances, as in the Phase 4 generator.
    # Chunk rows so the longest receptors never require an N*N*3 allocation.
    n=len(seq)
    with dp.open("w",encoding="ascii",newline="\n") as f:
        for start in range(0,n,128):
            a=coords[start:start+128,None,:]-coords[None,:,:]
            dist=np.minimum(np.sqrt(np.sum(a*a,axis=2)),CUTOFF)
            np.savetxt(f,dist,delimiter=",",fmt="%.4f")
    ip.write_bytes("".join(f"{v}\n" for v in idx).encode("ascii"))
    # Independent readback: parse every stored number, compare each row with
    # hypot-based euclidean distances, then check symmetry and diagonal.
    stored=np.loadtxt(dp,delimiter=",",dtype=np.float64,ndmin=2)
    if stored.shape!=(n,n) or not np.isfinite(stored).all() or np.min(stored)<0 or np.max(stored)>CUTOFF:
        raise ValueError(f"Invalid matrix: {dp}")
    if not np.array_equal(stored,stored.T) or np.any(np.diag(stored)!=0):
        raise ValueError(f"Asymmetric matrix/nonzero diagonal: {dp}")
    if ip.read_text(encoding="ascii").splitlines()!=[str(v) for v in idx]:
        raise ValueError(f"Index readback mismatch: {ip}")
    max_delta=0.0
    for start in range(0,n,128):
        a=coords[start:start+128,None,:]-coords[None,:,:]
        check=np.minimum(np.hypot(np.hypot(a[:,:,0],a[:,:,1]),a[:,:,2]),CUTOFF)
        max_delta=max(max_delta,float(np.max(np.abs(stored[start:start+128]-check))))
    if max_delta>0.00005001: raise ValueError(f"Matrix roundoff exceeded: {dp}, {max_delta}")
    return dict(state=state,panel=panel,id=name,chain=row["chain"],model_method=row["method"],
                sequence_length=n,sequence_sha256=sha_bytes(seq.encode("ascii")),topology_sha256=sha_bytes(tm.encode("ascii")),
                pdb=rel_pdb.as_posix(),pdb_sha256=sha_file(pdb),
                matrix=drel.as_posix(),matrix_sha256=sha_file(dp),matrix_bytes=dp.stat().st_size,
                index=irel.as_posix(),index_sha256=sha_file(ip),index_bytes=ip.stat().st_size,
                matrix_values=n*n,index_values=n,distance_unit="angstrom",distance_cutoff="50.0",decimal_places=4,
                max_abs_rounding_error=f"{max_delta:.10f}",mapping="exact_full_sequence_1_based",validation="pass")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path("Data"),help="Original Data root (read-only)")
    parser.add_argument("--coordinates",type=Path,required=True,help="Root containing active/inactive/alphafold_pdb")
    parser.add_argument("--output",type=Path,required=True,help="New dedicated output root")
    parser.add_argument("--workers",type=int,default=4)
    args=parser.parse_args()
    data=args.data.resolve();coords=args.coordinates.resolve();out=args.output.resolve()
    if out==data or data in out.parents or out==coords or coords in out.parents:
        parser.error("Output must be separate from primary Data and coordinates roots")
    if out.exists() and any(out.iterdir()): parser.error("Output must be empty")
    if args.workers<1: parser.error("Workers must be positive")
    manifest=data/"audit/activation_state_2026-12-20/state_matched_candidates.csv"
    selected=read_csv(manifest); canonical=read_csv(data/"sequences/manifest.csv")
    chosen={}
    for r in selected:
        key=(safe(r["panel"]),safe(r["id"]),r["state"])
        if key in chosen or r["state"] not in STATES or r["chain"]!="A" or r["status"]!="exploratory_label_and_geometry_screen_only":
            raise ValueError(f"Invalid cohort row {key}")
        chosen[key]=r
    roster={s:{(p,i) for p,i,t in chosen if t==s} for s in STATES}
    if roster["active"]!=roster["inactive"]: raise ValueError("Asymmetric state cohort")
    pairs=roster["active"]; panels=sorted({p for p,i in pairs})
    canon={(r["panel"],r["id"]):r for r in canonical}
    if not pairs<=canon.keys(): raise ValueError("Missing canonical receptor")
    jobs=[];panel_results=[]
    for panel in panels:
        fa=data/"sequences/fasta"/f"{panel}.fasta"
        top=data/"sequences/tmregions"/f"{panel}_predicted_topologies.3line"
        seqs=fasta(fa); tops=topology(top)
        # Canonical panel order must agree with input FASTA and topology IDs.
        ordered=sorted([r for r in canonical if r["panel"]==panel],key=lambda r:int(r["position"]))
        if list(seqs)!=[r["id"] for r in ordered] or set(seqs)!=set(tops):
            raise ValueError(f"Primary inputs disagree with canonical panel: {panel}")
        ids=[r["id"] for r in ordered if (panel,r["id"]) in pairs]
        fa_b=b"";tm_b=b""
        for name in ids:
            seq=seqs[name];header,topseq,tm=tops[name];r=canon[(panel,name)]
            if seq!=topseq or len(seq)!=int(r["aa"]) or sha_bytes(seq.encode("ascii"))!=r["sha256"] or len(tm)!=len(seq) or "M" not in tm:
                raise ValueError(f"Primary sequence/topology mismatch: {panel}/{name}")
            fa_b+=f">{name}\n{seq}\n".encode("ascii")
            tm_b+=f"{header}\n{seq}\n{tm}\n".encode("ascii")
            for s in STATES: jobs.append((chosen[(panel,name,s)],seq,header,tm,coords,out))
        for s in STATES:
            f=out/s/"sequences/fasta"/f"{panel}.fasta";f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(fa_b)
            f=out/s/"sequences/tmregions"/f"{panel}_predicted_topologies.3line";f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(tm_b)
        panel_results.append(dict(panel=panel,receptors_per_state=len(ids),models=2*len(ids),
                                  fasta_sha256=sha_bytes(fa_b),topology_3line_sha256=sha_bytes(tm_b),
                                  original_fasta_sha256=sha_file(fa),original_topology_sha256=sha_file(top)))
    if len(jobs)!=len(chosen): raise ValueError("Incomplete jobs")
    jobs.sort(key=lambda j:len(j[1]),reverse=True)
    results=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(generate,j):j for j in jobs}
        for future in as_completed(futures):
            results.append(future.result())
            if len(results)%20==0 or len(results)==len(jobs): print(f"{len(results)}/{len(jobs)} matrices and indices verified",flush=True)
    results.sort(key=lambda r:(r["panel"],int(canon[(r["panel"],r["id"])]["position"]),r["state"]))
    write_csv(out/"distance_manifest.csv",results);write_csv(out/"panel_manifest.csv",panel_results)
    print(f"Verified {len(results)} models, {len(pairs)} receptors, {len(panels)} panels; "
          f"{sum(r['matrix_values'] for r in results):,} distances and {sum(r['index_values'] for r in results):,} indices",flush=True)

if __name__=="__main__": main()
