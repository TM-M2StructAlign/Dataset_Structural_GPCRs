#!/usr/bin/env python3
"""Run six newly added GPCR panels with actual installed MSA programs.
Each method writes raw tool output and logs to a separate job directory.
"""
import argparse,concurrent.futures,csv,hashlib,json,os,pathlib,shutil,subprocess,time
from pathlib import Path
PANELS=['Melatonin','Nucleotide','Steroid','Alicarboxylic_acid','Retinal','Proton']
METHODS=['clustalw','kalign','mafft','muscle5','tcoffee','caretta','foldmason','mtmalign','mustang','usalign']
TOOLS={'clustalw':'clustalw/usr/bin/clustalw','kalign':'kalign34/usr/bin/kalign','mafft':'mafft/usr/lib/mafft/bin/mafft','muscle5':'muscle/usr/bin/muscle','tcoffee':'t-coffee/usr/bin/t_coffee','caretta':'carettaenv/bin/caretta-cli','foldmason':'foldmason/foldmason/bin/foldmason','mtmalign':'mtmalign/bin/mtm-align','mustang':'mustang/usr/bin/mustang','usalign':'usalign/USalign'}
def fasta(path):
    d={};k=None
    for l in path.read_text().splitlines():
        if l.startswith('>'):
            k=l[1:].split()[0];d[k]=''
        elif k:d[k]+=l.strip()
    return d
def run(panel,method,a):
    tools=a.tools.resolve();data=a.data.resolve();job=a.jobs.resolve()/panel/method
    job.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    env.update(OMP_NUM_THREADS='1',NUMBA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',MAFFT_BINARIES=str(tools/'mafft/usr/lib/mafft/lib/mafft'))
    env['PATH']=str(tools/'clustalw/usr/bin')+':'+str(tools/'muscle/usr/bin')+':'+str(tools/'mafft/usr/bin')+':'+str(tools/'kalign34/usr/bin')+':'+env['PATH']
    exe=str(tools/TOOLS[method])
    if not Path(exe).is_file():return dict(panel=panel,method=method,status='not_installed')
    fa=data/'sequences/fasta'/f'{panel}.fasta';seq=fasta(fa);shutil.copyfile(fa,job/'input.fasta')
    pdbdir=data/'alphafold_pdb'/panel
    pdbs=[pdbdir/f'{n}.pdb' for n in seq];assert all(p.is_file() for p in pdbs)
    args=[exe]; stdout_to_alignment=False
    if method=='clustalw':
        args+=['-INFILE=input.fasta','-ALIGN','-TYPE=PROTEIN','-OUTPUT=FASTA','-OUTFILE=alignment.fasta','-OUTORDER=INPUT']
    elif method=='kalign':args+=['-i','input.fasta','-o','alignment.fasta','--format','fasta','--type','protein','--nthreads','1']
    elif method=='mafft':args+=['--auto','--thread','1','input.fasta']; stdout_to_alignment=True
    elif method=='muscle5':args+=['-align','input.fasta','-output','alignment.fasta','-threads','1']
    elif method=='tcoffee':
        args+=['-seq','input.fasta','-outfile','alignment.fasta','-output','fasta_aln','-method','slow_pair','-n_core','1','-outorder','input']
        env['HOME']=str(job/'home');(job/'home').mkdir(exist_ok=True)
    elif method=='caretta':
        args+=[str(pdbdir),'--output','caretta_results','--fasta','--no-pdb','--threads','1']
    elif method=='foldmason':
        args+=['easy-msa',*[str(p) for p in pdbs],'alignment','tmp','--threads','1']
    elif method=='mtmalign':
        (job/'pdb_list.txt').write_text(''.join(str(p)+'\n' for p in pdbs))
        args+=['-i','pdb_list.txt','-o','result.pdb','-outdir',str(job)]
    elif method=='mustang':
        (job/'description').write_text('> '+str(pdbdir)+'\n'+''.join('+ '+p.name+'\n' for p in pdbs))
        args+=['-f','description','-o','alignment','-F','fasta','-s','ON','-r','ON']
    elif method=='usalign':
        (job/'pdb_list.txt').write_text(''.join(p.name+'\n' for p in pdbs))
        args+=['-dir',str(pdbdir)+'/',str(job/'pdb_list.txt'),'-mm','4','-outfmt','1'];stdout_to_alignment=True
    record=dict(panel=panel,method=method,command=json.dumps(args),input_sha256=hashlib.sha256(fa.read_bytes()).hexdigest())
    start=time.monotonic()
    try:
        out=job/('alignment.fasta' if stdout_to_alignment else 'stdout.log')
        with out.open('wb') as o,(job/'stderr.log').open('wb') as e:
            p=subprocess.run(args,cwd=job,env=env,stdout=o,stderr=e,timeout=a.timeout)
        record.update(exit_code=p.returncode,status='ran' if p.returncode==0 else 'failed',seconds=round(time.monotonic()-start,3))
    except subprocess.TimeoutExpired:
        record.update(exit_code=-1,status='timeout',seconds=round(time.monotonic()-start,3))
    (job/'run.json').write_text(json.dumps(record,indent=2))
    print(panel,method,record['status'],record['seconds'],flush=True)
    return record
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,required=True);p.add_argument('--tools',type=Path,required=True);p.add_argument('--jobs',type=Path,required=True)
    p.add_argument('--panels',nargs='+',default=PANELS);p.add_argument('--methods',nargs='+',default=METHODS);p.add_argument('--workers',type=int,default=4);p.add_argument('--timeout',type=int,default=300)
    a=p.parse_args()
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        results=list(pool.map(lambda x:run(*x,a),[(p,m) for p in a.panels for m in a.methods]))
    print('Completed',len(results),flush=True)
if __name__=='__main__':main()
