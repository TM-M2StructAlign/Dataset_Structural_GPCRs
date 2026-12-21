import run,sys,concurrent.futures as cf
jobs=[]
for n,q in run.panels.items():
 for a in sys.argv[2:]:
  f=run.D/f'precomputed/{n}/{a}_{n}.fasta'
  if f.exists():run.check(run.read(f),q)
  else:jobs.append((n,a))
print(jobs,flush=True)
with cf.ThreadPoolExecutor(int(sys.argv[1])) as ex:list(ex.map(run.run,sorted(jobs,key=lambda j:sum(map(len,run.panels[j[0]].values())))))
