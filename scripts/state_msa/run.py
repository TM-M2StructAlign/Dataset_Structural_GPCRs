from pathlib import Path as P
import hashlib,sys,time,json,subprocess as sp,concurrent.futures as cf,os,traceback
R=P.cwd()
D=R/'work/Data'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 d={}
 for r in p.read_text().strip().split('>')[1:]:
  h,*s=r.splitlines()
  i=P(h.split()[0]).name.split('.pdb')[0].split(':')[0]
  assert i not in d,i
  d[i]=''.join(s).strip().upper()
 return d
def check(a,q):
 assert set(a)==set(q),set(a)^set(q)
 assert len(set(map(len,a.values())))==1
 for i,s in a.items():assert s.replace('-','')==q[i],(i,len(s.replace('-','')),len(q[i]))
 assert not any(set(c)=={'-'} for c in zip(*a.values()))
def inputs():
 panels={}
 for p in sorted((D/'sequences/tmregions').glob('*active_predicted_topologies.3line')):
  n=p.name.split('_predicted')[0]
  t=p.read_text().splitlines()
  q={}
  for j in range(0,len(t),3):
   h,s,l=t[j:j+3];i=h[1:].split()[0]
   assert h.startswith('>') and i not in q and len(s)==len(l),(n,i)
   q[i]=s
  assert q==read(D/f'sequences/fasta/{n}.fasta'),n
  b=D/'alphafold_pdb'/n
  assert {x.stem for x in b.glob('*.pdb')}==set(q),n
  panels[n]=q
 assert len(panels)==28 and sum(map(len,panels.values()))==452
 for n,q in panels.items():
  if n.endswith('_active'):
   m=n[:-6]+'inactive'
   assert list(q.items())==list(panels[m].items())
   for i in q:assert sha(D/f'alphafold_pdb/{n}/{i}.pdb')!=sha(D/f'alphafold_pdb/{m}/{i}.pdb'),i
 return panels
panels=inputs()
def run(task):
 n,a=task;q=panels[n];start=time.monotonic()
 w=R/'jobs'/n/a;w.mkdir(parents=True,exist_ok=True)
 files=[i+'.pdb' for i in q]
 hashes={}
 for f in files:
  p=D/'alphafold_pdb'/n/f
  hashes[f]=sha(p)
  if not (w/f).exists():(w/f).symlink_to(p)
  assert (w/f).resolve()==p.resolve()
 (w/'list').write_text(''.join(x+'\n' for x in files))
 cmd,out={'foldmason':(['foldmason/bin/foldmason','easy-msa',*files,'f','tmp','--threads','1'],'f_aa.fa'),
 'mustang':(['mu/usr/bin/mustang','-i',*files,'-o','m','-F','fasta','-s','OFF'],'m.afasta'),
 'mtmalign':([os.environ.get('MTM_BINARY','mTM-align-code/src/mTM-align'),'-i','list'],'mTM_result/result.fasta'),
 'usalign':(['USalign-master/USalign','-dir','./','list','-mm','4','-outfmt','1'],'u.fa'),
 'caretta':(['env/bin/python',str(R/'care.py'),*files],'c.fa')}[a]
 cmd[0]=str(R/cmd[0]);dest=D/f'precomputed/{n}/{a}_{n}.fasta'
 meta=dict(panel=n,method=a,pdb=hashes,command=cmd,binary=sha(P(cmd[0])))
 log=w/'qc.json'
 if log.exists() and dest.exists():
  old=json.loads(log.read_text())
  if all(old.get(k)==v for k,v in meta.items()) and old.get('output')==sha(dest):check(read(dest),q);return
 try:
  (w/out).unlink(missing_ok=True)
  with (w/'stdout').open('w') as o,(w/'stderr').open('w') as e:
   sp.run(cmd,cwd=w,stdout=o,stderr=e,check=True,timeout=172800,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',NUMBA_NUM_THREADS='1'))
  if a=='usalign':(w/out).write_text((w/'stdout').read_text().split('#')[0])
  v=read(w/out);check(v,q)
  dest.write_text(''.join(f'>{i}\n{v[i]}\n' for i in q))
  meta.update(output=sha(dest),width=len(next(iter(v.values()))))
 except Exception:meta['error']=traceback.format_exc()
 meta['seconds']=round(time.monotonic()-start,3)
 log.write_text(json.dumps(meta,indent=2));print(n,a,meta['seconds'],meta.get('error','OK').splitlines()[-1][:130],flush=True)
if __name__=='__main__':
 print([(k,len(v)) for k,v in panels.items() if k.endswith('_active')],flush=True)
 with cf.ThreadPoolExecutor(int(sys.argv[1])) as ex:list(ex.map(run,[(n,a) for n in sorted(panels,key=lambda n:len(panels[n])) for a in sys.argv[2:]]))
