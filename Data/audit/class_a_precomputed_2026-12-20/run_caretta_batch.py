#!/usr/bin/env python3
"""Invoke the same Caretta 0.1.2 API used by caretta-cli, compiling Numba once."""
import argparse,contextlib,hashlib,json,time,traceback
from pathlib import Path
from caretta import multiple_alignment

p=argparse.ArgumentParser()
p.add_argument('--data',type=Path,required=True);p.add_argument('--jobs',type=Path,required=True)
p.add_argument('--panels',nargs='+',required=True)
a=p.parse_args()
multiple_alignment.trigger_numba_compilation()
for panel in a.panels:
 job=a.jobs.resolve()/panel/'caretta';job.mkdir(parents=True,exist_ok=True)
 pdb=a.data.resolve()/'alphafold_pdb'/panel;fa=a.data/'sequences/fasta'/f'{panel}.fasta'
 start=time.monotonic();command=['caretta.StructureMultiple.align_from_pdb_files',str(pdb),'gap_open_penalty=1.0','gap_extend_penalty=0.01','consensus_weight=1.0','full=False','num_threads=1','write_fasta=True','write_pdb=False','write_features=False']
 status='ran';rc=0
 try:
  with (job/'stdout.log').open('w') as o,(job/'stderr.log').open('w') as e,contextlib.redirect_stdout(o),contextlib.redirect_stderr(e):
   try:
    multiple_alignment.StructureMultiple.align_from_pdb_files(input_pdb=pdb,gap_open_penalty=1.0,gap_extend_penalty=0.01,consensus_weight=1.0,full=False,output_folder=job/'caretta_results',num_threads=1,write_fasta=True,write_pdb=False,write_features=False,only_dssp=False,write_class=False,write_matrix=False,verbose=True)
   except Exception:
    traceback.print_exc();raise
 except Exception:status='failed';rc=1
 record=dict(panel=panel,method='caretta',command=json.dumps(command),input_sha256=hashlib.sha256(fa.read_bytes()).hexdigest(),status=status,exit_code=rc,seconds=round(time.monotonic()-start,3))
 (job/'run.json').write_text(json.dumps(record,indent=2)); print(panel,status,record['seconds'],flush=True)
