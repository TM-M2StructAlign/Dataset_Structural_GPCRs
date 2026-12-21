#!/usr/bin/env python3
"""Create both state-specific names for sequence-only and reference resources.
Projected historical MSAs are seeds, not independently recomputed baselines.
No structure-based method is read or generated.
"""
import argparse,csv,hashlib,itertools,re
from pathlib import Path

METHODS=('clustalw','kalign','mafft','muscle5','tcoffee','tmaligner','control_center_star')
STATES=('active','inactive')
GAP='-.'
def sha(b):return hashlib.sha256(b).hexdigest()
def records(path):
    with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def csv_bytes(rows,fields):
    import io
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
    return f.getvalue().encode()
def fasta(path):
    out={}; name=None
    for line in path.read_text().splitlines():
        line=line.strip()
        if not line:continue
        if line.startswith('>'):
            name=line[1:].split()[0]
            if name in out:raise ValueError(f'Duplicate {name}: {path}')
            out[name]=''
        elif name is None:raise ValueError(f'Invalid FASTA {path}')
        else:out[name]+=line.upper().replace('.','-')
    return out
def fasta_bytes(rows):return ''.join(f'>{n}\n{s}\n' for n,s in rows.items()).encode()
def ungap(s):return s.replace('-','')
def project(rows,ids):
    if not set(ids)<=rows.keys() or len({len(s) for s in rows.values()})!=1:raise ValueError('Missing rows or unequal alignment widths')
    keep=[i for i in range(len(next(iter(rows.values())))) if any(rows[n][i]!='-' for n in ids)]
    projected={n:''.join(rows[n][i] for i in keep) for n in ids}
    assert all(ungap(projected[n])==ungap(rows[n]) for n in ids)
    return projected,keep
def topologies(path):
    lines=path.read_text().splitlines()
    if len(lines)%3:raise ValueError(f'Invalid 3line: {path}')
    return {h[1:].split()[0]:(seq,mask) for h,seq,mask in zip(lines[::3],lines[1::3],lines[2::3])}
def gff_bytes(top):
    names={'I':'inside','O':'outside','M':'transmembrane_polypeptide_region','S':'signal_peptide'}
    lines=['##gff-version 3','# Derived from the exact matched-state DeepTMHMM 3line; 1-based inclusive coordinates.']
    for n,(seq,mask) in top.items():
        lines.append(f'##sequence-region {n} 1 {len(seq)}')
        start=1
        for i,(label,group) in enumerate(itertools.groupby(mask),1):
            length=sum(1 for _ in group);end=start+length-1
            lines.append(f'{n}\tDeepTMHMM\t{names[label]}\t{start}\t{end}\t.\t.\t.\tID={n}.region{i};Topology={label}')
            start=end+1
        assert start==len(seq)+1
    return ('\n'.join(lines)+'\n').encode()
def run(primary,output,panel_manifest,audit):
    evidence=[]; seeded=[]; views=[]; top_sources=[]
    original_sources=records(primary/'sequences/tmregions/topology_sources.csv')
    def emit(rel,b,panel,state,role,source,status):
        dst=output/rel
        if dst.exists() and dst.read_bytes()!=b:raise ValueError(f'Refusing to overwrite {dst}')
        dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
        evidence.append(dict(dataset=f'{panel}_{state}',role=role,path=rel,source=source,status=status,sha256=sha(b),bytes=len(b)))
    def pair(panel,relformat,b,role,source,status):
        for s in STATES:emit(relformat.format(ds=f'{panel}_{s}'),b,panel,s,role,source,status)
    for row in records(panel_manifest):
        panel=row['panel'];ds=panel+'_active'; fa=output/'sequences/fasta'/f'{ds}.fasta';topfile=output/'sequences/tmregions'/f'{ds}_predicted_topologies.3line'
        seq=fasta(fa);ids=list(seq);top=topologies(topfile)
        assert len(ids)==int(row['receptors_per_state']) and list(top)==ids
        assert all(top[n][0]==seq[n] and len(top[n][1])==len(seq[n]) for n in ids)
        assert sha(fa.read_bytes())==row['fasta_sha256'] and sha(topfile.read_bytes())==row['topology_3line_sha256']
        for s in STATES:
            d=f'{panel}_{s}';assert (output/'sequences/fasta'/f'{d}.fasta').read_bytes()==fa.read_bytes()
            assert (output/'sequences/tmregions'/f'{d}_predicted_topologies.3line').read_bytes()==topfile.read_bytes()
        pair(panel,'sequences/gff3/{ds}.gff3',gff_bytes(top),'gff3',f'sequences/tmregions/{panel}_predicted_topologies.3line','derived_from_exact_topology')
        original_top=topologies(primary/'sequences/tmregions'/f'{panel}_predicted_topologies.3line')
        assert all(original_top[n]==top[n] for n in ids)
        sources_by_id={x['id']:x for x in original_sources if x['panel']==panel}
        for s in STATES:
            for n in ids:
                if n in sources_by_id:
                    x=sources_by_id[n]
                    assert x['sequence_sha256']==sha(seq[n].encode()) and x['mask_sha256']==sha(top[n][1].encode())
                else:
                    mask=top[n][1]; ranges=';'.join(f'{m.start()+1}-{m.end()}' for m in re.finditer(r'M+',mask))
                    x=dict(panel=panel,id=n,source='historical_3line_preserved',evidence=f'sequences/tmregions/{panel}_predicted_topologies.3line',source_url='',sequence_sha256=sha(seq[n].encode()),mask_sha256=sha(mask.encode()),tm_ranges_1_based=ranges)
                top_sources.append(dict(x,panel=f'{panel}_{s}',original_panel=panel))
        # Full reference: preserve all surviving correspondences, compact columns that become empty.
        root='GPCRdb_reference_alignments'
        full=f'{root}/{panel}.fasta';source_rows=fasta(primary/full)
        new,keep=project(source_rows,ids)
        assert all(ungap(new[n])==seq[n] for n in ids),f'Full reference mismatch: {panel}'
        pair(panel,root+'/{ds}.fasta',fasta_bytes(new),'full_reference',full,'restricted_reference_not_new_alignment')
        for mask in ('tm1_tm7','tm1_tm7_h8'):
            source=f'{root}/{mask}/{panel}.fasta';rows=fasta(primary/source)
            new,keep=project(rows,ids)
            cols=records(primary/f'{root}/{mask}/{panel}.columns.csv')
            assert len(cols)==len(next(iter(rows.values())))
            assert all(int(c['reference_column'])==i+1 for i,c in enumerate(cols))
            selected=[dict(cols[j],reference_column=i+1) for i,j in enumerate(keep)]
            pair(panel,f'{root}/{mask}/{{ds}}.fasta',fasta_bytes(new),'numbered_reference',source,'restricted_reference')
            pair(panel,f'{root}/{mask}/{{ds}}.columns.csv',csv_bytes(selected,list(cols[0])),'numbered_columns',f'{root}/{mask}/{panel}.columns.csv','retained_columns_renumbered')
            for s in STATES:views.append(dict(panel=f'{panel}_{s}',original_panel=panel,mask=mask,columns=len(keep),receptors=len(ids),source=f'{root}/{mask}/{panel}.fasta'))
        original=fasta(primary/'sequences/fasta'/f'{panel}.fasta')
        exact=original==seq and row['original_fasta_sha256']==row['fasta_sha256'] and row['original_topology_sha256']==row['topology_3line_sha256']
        for method in METHODS:
            source=f'precomputed/{panel}/{method}_{panel}.fasta';path=primary/source
            if not path.is_file():
                for s in STATES:seeded.append(dict(dataset=f'{panel}_{s}',method=method,output_method='',source=source,status='not_available_original',output='',sha256=''))
                continue
            before=fasta(path)
            if not set(ids)<=before.keys() or any(ungap(before[n])!=seq[n] for n in ids):
                for s in STATES:seeded.append(dict(dataset=f'{panel}_{s}',method=method,output_method='',source=source,status='incompatible_original',output='',sha256=''))
                continue
            new,keep=project(before,ids)
            if exact and set(before)==set(seq):
                # Keep verified historical alignment itself, not a newly claimed tool run.
                outmethod=method;b=path.read_bytes();status='reused_exact_membership'
            else:
                outmethod='projected_'+method;b=fasta_bytes(new);status='projected_seed_not_recomputed_baseline'
            for s in STATES:
                d=f'{panel}_{s}';rel=f'precomputed/{d}/{outmethod}_{d}.fasta'
                emit(rel,b,panel,s,'sequence_or_topology_seed',source,status)
                seeded.append(dict(dataset=d,method=method,output_method=outmethod,source=source,status=status,output=rel,sha256=sha(b)))
    audit.mkdir(parents=True,exist_ok=True)
    for name,rows in [('named_metadata_manifest.csv',evidence),('sequence_seed_manifest.csv',seeded),('named_reference_views.csv',views),('named_topology_sources.csv',top_sources)]:
        (audit/name).write_bytes(csv_bytes(rows,list(rows[0])))
    print(f'{len(evidence)} state-named metadata files; {len(views)} numbered reference views; {len(top_sources)} topology provenance records.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--primary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--panels',type=Path,required=True);p.add_argument('--audit',type=Path,required=True);a=p.parse_args();run(a.primary,a.output,a.panels,a.audit)
