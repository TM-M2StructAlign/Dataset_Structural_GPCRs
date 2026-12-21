"""Independent reproducible checks for archived GPCRdb full-sequence references."""
import csv,gzip,json,hashlib,argparse
from pathlib import Path
from collections import Counter
def digest(b): return hashlib.sha256(b).hexdigest()
def fasta(path):
    out={}; key=None
    for line in path.read_text().splitlines():
        if line.startswith('>'):
            key=line[1:].split()[0]
            assert key not in out,(path,key)
            out[key]=''
        elif line.strip():
            assert key is not None, path
            out[key]+=line.strip()
    assert out,path
    return out
def ungap(s): return s.replace('-','').replace('.','')
def rows(p):
    with p.open(newline='') as f: return list(csv.DictReader(f))
def write_csv(p, rr):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]),lineterminator='\n');w.writeheader();w.writerows(rr)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');args=ap.parse_args()
    a=Path(__file__).resolve().parent;db=a.parents[2]
    sources={}
    for x in json.loads((a/'source_snapshots.json').read_text()):
        data=(a/x['archive_file']).read_bytes()
        assert digest(data)==x['archive_sha256'] and len(data)==x['archive_bytes']
        raw=gzip.decompress(data) if x['archive_file'].endswith('.gz') else data
        assert digest(raw)==x['sha256'] and len(raw)==x['bytes'] and x['http_status']==200
        sources[x['name']]=json.loads(raw)
    entries=rows(db/'sequences/manifest.csv')
    panels={}
    for x in entries: panels.setdefault(x['panel'],[]).append(x)
    new={'Melatonin','Nucleotide','Steroid','Alicarboxylic_acid','Retinal','Proton'}
    ref=db/'GPCRdb_reference_alignments'
    assert set(panels)=={x.stem for x in ref.glob('*.fasta')}
    report=[]; by_panel=[]
    for panel,group in sorted(panels.items()):
        seq=fasta(db/'sequences/fasta'/f'{panel}.fasta')
        aln=fasta(ref/f'{panel}.fasta')
        ids=[x['id'] for x in group]
        assert set(ids)==set(seq)==set(aln),(panel,'membership')
        widths={len(s) for s in aln.values()}
        assert len(widths)==1,(panel,widths)
        if panel in new:
            raw=sources[panel]
            assert list(aln)==ids and set(raw)==set(aln)
            assert all(raw[k]==aln[k] for k in ids)
        exact=0
        for x in group:
            k=x['id']; s=seq[k]; q=ungap(aln[k])
            assert len(s)==int(x['aa']) and digest(s.encode())==x['sha256']
            status='exact_full_sequence' if q==s else 'partial_upstream_N_term_omission'
            if q==s: exact+=1
            else:
                assert k=='agrv1_human' and panel=='classB2' and len(s)==6306 and len(q)==5061 and s[1245:]==q
            report.append({'panel':panel,'id':k,'benchmark_aa':len(s),'reference_aa':len(q),'coverage_fraction':f'{len(q)/len(s):.6f}','alignment_columns':next(iter(widths)),'sequence_status':status,'first_benchmark_position':1 if q==s else 1246,'last_benchmark_position':len(s),'full_sequence_evaluation_eligible':'yes' if q==s else 'no','source':'GPCRdb_API_2026-12-21_UTC' if panel in new else 'historical_GPCRdb_reference'})
        by_panel.append({'panel':panel,'records':len(ids),'alignment_columns':next(iter(widths)),'exact_full_sequence':exact,'partial':len(ids)-exact})
    assert len(report)==316 and sum(x['sequence_status']=='exact_full_sequence' for x in report)==315
    assert all(x['partial']==0 for x in by_panel if x['panel']!='classB2')
    original=fasta(db/'sequences/fasta/classB2.fasta'); fresh=sources['classB2']; protein=sources['agrv1_protein']; residues=sources['agrv1_residues']; nterm=sources['agrv1_nterm_alignment']
    assert set(original)==set(fresh) and len(set(map(len,fresh.values())))==1
    assert all(ungap(v)==original[k] for k,v in fresh.items() if k!='agrv1_human')
    s=original['agrv1_human']; q=ungap(fresh['agrv1_human'])
    assert protein['accession']=='Q8WXG9' and protein['sequence']==s
    assert q==s[1245:]==ungap(fasta(ref/'classB2.fasta')['agrv1_human'])
    assert len(residues)==6306 and [r['sequence_number'] for r in residues]==list(range(1,6307))
    assert ''.join(r['amino_acid'] for r in residues)==s
    assert all(x['protein_segment']=='N-term' and x['display_generic_number'] is None for x in residues[:1245])
    assert ungap(nterm['agrv1_human'])==s[1245:5622] and all(x['protein_segment']=='N-term' for x in residues[:5622])
    m=[x for x in rows(ref/'numbered_residue_map.csv') if x['id']=='agrv1_human']
    assert len(m)==172 and all(int(x['benchmark_position'])>1245 and s[int(x['benchmark_position'])-1]==x['aa'] for x in m)
    cov=Counter(x['segment'] for x in m)
    assert cov['H8']==13 and sum(cov.values())-cov['H8']==159
    if args.write:
        write_csv(a/'receptor_validation.csv',report)
        write_csv(a/'panel_validation.csv',by_panel)
    else:
        assert rows(a/'receptor_validation.csv')==[{k:str(v) for k,v in x.items()} for x in report]
        assert rows(a/'panel_validation.csv')==[{k:str(v) for k,v in x.items()} for x in by_panel]
    print('PASS: 15 references; 316 receptors; 315 exact full-sequence; AGRV1 suffix 1246–6306; 172 mapped numbered positions retained; 32/32 exact additions')
if __name__=='__main__': main()
