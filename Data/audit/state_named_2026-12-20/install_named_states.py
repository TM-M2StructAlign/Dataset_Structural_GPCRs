#!/usr/bin/env python3
"""Install verified matched-state artifacts using Transept's dataset-name convention."""
import argparse,csv,hashlib,shutil
from pathlib import Path

def records(path):
    with path.open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--generated',type=Path,required=True,help='Verified state_screened_transept_generated root')
    p.add_argument('--data',type=Path,default=Path('Data'))
    p.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent.parent/'state_distances_2026-12-20/distance_manifest.csv')
    p.add_argument('--panels',type=Path,default=Path(__file__).resolve().parent.parent/'state_distances_2026-12-20/panel_manifest.csv')
    a=p.parse_args()
    generated=a.generated.resolve();data=a.data.resolve()
    if generated==data or data in generated.parents or generated in data.parents:
        p.error('Use separate generated and Data roots.')
    actions=[]
    for r in records(a.manifest):
        state,panel,name=r['state'],r['panel'],r['id']
        ds=f'{panel}_{state}'
        for k,rel in [('pdb',f'alphafold_pdb/{ds}/{name}.pdb'),
                      ('matrix',f'distances/{ds}/{name}_D.csv'),
                      ('index',f'distances/{ds}/{name}_idx.csv')]:
            actions.append((generated/r[k],data/rel,r[k+'_sha256']))
    for r in records(a.panels):
        panel=r['panel']
        for state in ('active','inactive'):
            ds=f'{panel}_{state}'
            for source,dst,h in [
              (f'{state}/sequences/fasta/{panel}.fasta',f'sequences/fasta/{ds}.fasta',r['fasta_sha256']),
              (f'{state}/sequences/tmregions/{panel}_predicted_topologies.3line',f'sequences/tmregions/{ds}_predicted_topologies.3line',r['topology_3line_sha256'])]:
                actions.append((generated/source,data/dst,h))
    if len({dst for _,dst,_ in actions})!=len(actions):
        raise ValueError('Duplicate destination')
    for src,dst,expected in actions:
        if generated not in src.resolve().parents or data not in dst.resolve().parents:
            raise ValueError(f'Unsafe path: {src} -> {dst}')
        if not src.is_file() or digest(src)!=expected:
            raise ValueError(f'Missing or changed source: {src}')
        if dst.exists() and (not dst.is_file() or digest(dst)!=expected):
            raise ValueError(f'Refusing to replace different data: {dst}')
    installed=0
    for src,dst,expected in actions:
        if not dst.exists():
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dst)
            if digest(dst)!=expected: raise ValueError(f'Copy mismatch: {dst}')
            installed+=1
    print(f'Verified {len(actions)} named state input files; installed {installed}, reused {len(actions)-installed}.')
if __name__=='__main__':main()
