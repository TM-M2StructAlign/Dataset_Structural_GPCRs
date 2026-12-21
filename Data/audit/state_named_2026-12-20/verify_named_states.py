#!/usr/bin/env python3
"""Verify named state inputs; --published-only permits only the declared absent large files."""
import argparse,csv,hashlib
from pathlib import Path
def read(path):
    with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def check(root,path,sha,size=None):
    p=root/path
    if root not in p.resolve().parents or not p.is_file():raise ValueError(f'Missing/unsafe {path}')
    if size is not None and p.stat().st_size!=int(size):raise ValueError(f'Size mismatch {path}')
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha:raise ValueError(f'Hash mismatch {path}')
    return p
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--data',type=Path,default=Path('Data'));p.add_argument('--published-only',action='store_true')
a=p.parse_args();root=a.data.resolve();audit=Path(__file__).resolve().parent
panels=read(audit/'named_panel_manifest.csv');rows=read(audit/'named_structure_manifest.csv');meta=read(audit/'named_metadata_manifest.csv')
assert len(panels)==28 and len(rows)==440
missing=0;checked=0
for x in rows:
    d=x['dataset'];n=x['id'];assert d==x['original_panel']+'_'+x['state']
    for k,rel in [('pdb',f'alphafold_pdb/{d}/{n}.pdb'),('matrix',f'distances/{d}/{n}_D.csv'),('index',f'distances/{d}/{n}_idx.csv')]:
        assert x[k]==rel
        if a.published_only and x[k+'_distribution']=='regenerate_and_install_locally' and not (root/rel).exists():
            missing+=1;continue
        path=check(root,rel,x[k+'_sha256'],x[k+'_bytes']);checked+=1
        if k=='index':assert path.read_text().splitlines()==[str(i+1) for i in range(int(x['sequence_length']))]
for d in panels:
    name=d['dataset'];assert d['fasta']==f'sequences/fasta/{name}.fasta' and d['topology']==f'sequences/tmregions/{name}_predicted_topologies.3line'
    check(root,d['fasta'],d['fasta_sha256']);check(root,d['topology'],d['topology_sha256'])
    assert sum(x['dataset']==name for x in rows)==int(d['receptors'])
for m in meta:check(root,m['path'],m['sha256'],m['bytes'])
for name in {x['original_panel'] for x in panels}:
    active=next(x for x in panels if x['dataset']==name+'_active');inactive=next(x for x in panels if x['dataset']==name+'_inactive')
    assert active['fasta_sha256']==inactive['fasta_sha256'] and active['topology_sha256']==inactive['topology_sha256']
    for arow,irow in zip((x for x in rows if x['dataset']==name+'_active'),(x for x in rows if x['dataset']==name+'_inactive')):
        assert arow['id']==irow['id'] and arow['index_sha256']==irow['index_sha256']
print(f'Verified {len(panels)} named datasets, {checked} structural files, {2*len(panels)} FASTA/topologies, {len(meta)} metadata files; {missing} explicitly deferred large files.')
