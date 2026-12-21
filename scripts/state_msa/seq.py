from run import *
import csv
with open('sequence.csv','w') as o:
 c=csv.writer(o);c.writerow(['dataset','source','status','detail'])
 for n,q in panels.items():
  base=n.rsplit('_',1)[0]
  folder=D/'precomputed'/n
  for p in list(folder.glob('projected_*.fasta'))+[R/'bench/Data/precomputed'/base/f'{a}_{base}.fasta' for a in ['clustalw','mafft','muscle5','kalign','tcoffee']]:
   try:
    v=read(p)
    assert set(q)<=set(v),'missing '+str(set(q)-set(v))
    rows=[v[i] for i in q]
    assert len(set(map(len,rows)))==1
    cols=[r for r in zip(*rows) if set(r)!={'-'}]
    u={i:''.join(col[j] for col in cols) for j,i in enumerate(q)}
    check(u,q)
    if p.name.startswith('projected_'):
     check(v,q);c.writerow([n,p.name,'complete',sha(p)])
    else:
     f=folder/p.name.replace(base+'.fasta',n+'.fasta')
     if f.exists():check(read(f),q);status='existing'
     else:
      f.write_text(''.join(f'>{i}\n{u[i]}\n' for i in q));status='reused'
     c.writerow([n,p.name,status,sha(f)])
   except Exception as e:c.writerow([n,p.name,'invalid',str(e)[:200]])
