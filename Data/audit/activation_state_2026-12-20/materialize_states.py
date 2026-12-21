#!/usr/bin/env python3
"""Recover the audited state-labelled coordinate files into a separate directory.
No primary data or existing state roots are modified. Only the selected cohort
is included. Exact canonical SHA-256 verification is obligatory.
"""
import argparse,csv,hashlib,io,os,urllib.request,zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=argparse.ArgumentParser()
p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('state_matched_candidates.csv'))
p.add_argument('--output',type=Path,required=True)
p.add_argument('--only',nargs='*',help='optional receptor IDs')
p.add_argument('--cache',type=Path,help='optional directory of GPCRdb-ID_state.zip archives from audit_pairs.py')
a=p.parse_args()
rows=list(csv.DictReader(a.manifest.open(newline='',encoding='utf-8')))
if a.only:
    rows=[r for r in rows if r['id'] in a.only]
    assert {r['id'] for r in rows}==set(a.only),'receptor absent from selection'
assert rows and {(r['panel'],r['id']) for r in rows if r['state']=='active'}=={(r['panel'],r['id']) for r in rows if r['state']=='inactive'}
def f(r):
    dest=a.output/r['state']/'alphafold_pdb'/r['panel']/(r['id']+'.pdb')
    if dest.exists():
        assert hashlib.sha256(dest.read_bytes()).hexdigest()==r['pdb_sha256'],f'Existing coordinate mismatch: {dest}'
        return
    name=r['download_url'].split('/')[-2].removesuffix('_full')+'.zip'
    cache=a.cache/name if a.cache else None
    if cache and cache.exists():raw=cache.read_bytes()
    else:
        with urllib.request.urlopen(r['download_url'],timeout=60) as response:raw=response.read()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files=[n for n in z.namelist() if n.lower().endswith('.pdb')]
        assert len(files)==1
        pdb=z.read(files[0]).replace(b'\r\n',b'\n')
    assert hashlib.sha256(pdb).hexdigest()==r['pdb_sha256'],f'Coordinate changed: {r["id"]} {r["state"]}'
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix('.tmp');tmp.write_bytes(pdb);os.replace(tmp,dest)
with ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(f,rows))
print(f'Verified {len(rows)} PDB files; {len(rows)//2} paired receptors.')
