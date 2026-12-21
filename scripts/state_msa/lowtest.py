import run,subprocess
from pathlib import Path
for n in ['Melatonin_active','Nucleotide_inactive']:
 w=Path('testlow')/n;w.mkdir(parents=True,exist_ok=True)
 (w/'list').write_text(''.join(str(run.D/f'alphafold_pdb/{n}/{i}.pdb')+'\n' for i in run.panels[n]))
 subprocess.run([run.R/'low/src/mTM-align','-i','list'],cwd=w,check=True)
 assert run.read(w/'mTM_result/result.fasta')==run.read(run.D/f'precomputed/{n}/mtmalign_{n}.fasta')
 print(n,'matched',flush=True)
