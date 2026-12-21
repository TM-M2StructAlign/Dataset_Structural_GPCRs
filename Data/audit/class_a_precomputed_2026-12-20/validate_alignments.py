#!/usr/bin/env python3
"""Normalize real aligner outputs; publish only exact sequence-recovering MSAs."""
import argparse,csv,hashlib,json,re
from pathlib import Path
PANELS=['Melatonin','Nucleotide','Steroid','Alicarboxylic_acid','Retinal','Proton']
METHODS=['clustalw','kalign','mafft','muscle5','tcoffee','caretta','foldmason','mtmalign','mustang','usalign','tmaligner']
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path,method):
 d={};name=None
 for line in path.read_text().splitlines():
  line=line.strip()
  if not line:continue
  if method=='usalign' and (line.startswith('#') or line=='$$$$'):continue
  if line.startswith('>'):
   token=line[1:].split()[0]
   if method in ('caretta','foldmason','mtmalign','mustang','usalign'):
    token=Path(token).name
    token=re.sub(r'\.pdb(?::[A-Za-z0-9]+)?$','',token,flags=re.I)
    # FoldMason sometimes appends a chain tag.
    token=re.sub(r'(?<=_human)_[A-Z]$','',token)
   if token in d:raise ValueError('duplicate ID '+token)
   name=token;d[name]=''
  else:
   if name is None or not re.fullmatch(r'[A-Za-z.\-]+',line):raise ValueError('invalid alignment row: '+line[:60])
   d[name]+=line.upper().replace('.','-')
 return d
def choose(job,method):
 if method=='caretta':
  files=list((job/'caretta_results').glob('*.fasta'))+list((job/'caretta_results').glob('*.fa'))
  if len(files)!=1:raise ValueError('Caretta FASTA files: '+str(files))
  return files[0]
 return job/({'foldmason':'alignment_aa.fa','mtmalign':'result.fasta','mustang':'alignment.afasta'}.get(method,'alignment.fasta'))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--data',type=Path,required=True);p.add_argument('--jobs',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();results=[]
 for panel in PANELS:
  fa=a.data/'sequences/fasta'/f'{panel}.fasta';seq=read(fa,'sequence'); 
  for method in METHODS:
   job=a.jobs/panel/method;rec=dict(panel=panel,method=method,receptors=len(seq),status='pending',alignment_columns='',input_sha256=sha(fa),raw_sha256='',output_path='',output_sha256='',removed_empty_columns='',seconds='',command='',reason='')
   r=job/'run.json'
   if not r.exists():
    rec.update(status='not_executed',reason='No local executable/source available' if method=='tmaligner' else 'Job not completed')
   else:
    j=json.loads(r.read_text());rec.update(seconds=j.get('seconds',''),command=j.get('command',''))
    if j['status']!='ran':
     rec.update(status=j['status'],reason='Nonzero exit/timeout; see logs')
    else:
     try:
      raw=choose(job,method);d=read(raw,method);rec['raw_sha256']=sha(raw)
      if set(d)!=set(seq):raise ValueError('IDs differ, missing='+str(sorted(set(seq)-set(d)))+' extra='+str(sorted(set(d)-set(seq))))
      if len(set(map(len,d.values())))!=1:raise ValueError('unequal alignment widths')
      bad=[n for n in seq if d[n].replace('-','')!=seq[n]]
      if bad:raise ValueError('ungapped amino-acid sequence mismatch: '+','.join(bad))
      w=len(next(iter(d.values())));keep=[i for i in range(w) if any(d[n][i]!='-' for n in seq)]
      out=a.output/'precomputed'/panel/f'{method}_{panel}.fasta';out.parent.mkdir(parents=True,exist_ok=True)
      b=''.join(f'>{n}\n'+''.join(d[n][i] for i in keep)+'\n' for n in seq).encode('ascii')
      out.write_bytes(b);assert read(out,'sequence').keys()==seq.keys()
      rec.update(status='verified',alignment_columns=len(keep),removed_empty_columns=w-len(keep),output_path=out.relative_to(a.output).as_posix(),output_sha256=sha(out))
     except Exception as e:rec.update(status='invalid_output',reason=str(e))
   results.append(rec)
 a.output.mkdir(parents=True,exist_ok=True)
 with (a.output/'alignment_manifest.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator='\n');w.writeheader();w.writerows(results)
 from collections import Counter
 print(Counter(x['status'] for x in results))
 for r in results:
  if r['status']!='verified':print(r['panel'],r['method'],r['status'],r['reason'])
if __name__=='__main__':main()
