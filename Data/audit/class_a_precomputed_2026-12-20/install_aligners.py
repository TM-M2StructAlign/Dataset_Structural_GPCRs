#!/usr/bin/env python3
"""Install pinned local binaries into a user-writable directory (Linux x86_64)."""
import argparse,hashlib,json,tarfile,urllib.request,subprocess,sys,venv
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--tools',type=Path,required=True)
p.add_argument('--with-caretta',action='store_true')
a=p.parse_args();root=a.tools.resolve();root.mkdir(parents=True,exist_ok=True);dl=root/'downloads';dl.mkdir(exist_ok=True)
sources=json.loads(Path(__file__).with_name('tool_sources.json').read_text())
for x in sources:
 if x['status']!='used':continue
 name=x['tool'];dest=dl/x['package'];d=root/name;d.mkdir(exist_ok=True)
 if not dest.exists():
  with urllib.request.urlopen(x['url'],timeout=180) as r,dest.open('wb') as f:
   while b:=r.read(2**20):f.write(b)
 with dest.open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=x['sha256']:raise ValueError(f'Hash mismatch: {dest}')
 if dest.suffix=='.deb':
  subprocess.run(['dpkg-deb','-x',str(dest),str(d)],check=True)
 else:
  with tarfile.open(dest) as archive:archive.extractall(d,filter='data')
 if name=='usalign':
  src=next(d.glob('USalign-*'));subprocess.run(['g++','-O3','-ffast-math','-o',str(d/'USalign'),str(src/'USalign.cpp')],check=True)
 print('Installed',name)
if a.with_caretta:
 env=root/'carettaenv';venv.EnvBuilder(with_pip=True).create(env)
 py=env/'bin/python'
 subprocess.run([str(py),'-m','pip','install','-r',str(Path(__file__).with_name('caretta_requirements.txt'))],check=True)
 # Caretta 0.1.2 + ProDy 2.6.1: only filename type compatibility. No alignment math changed.
 helper=next((env/'lib').glob('python*/site-packages/caretta/helper.py'))
 s=helper.read_text()
 for old,new in [('pd.parsePDB(pdb_file).select("protein")','pd.parsePDB(str(pdb_file)).select("protein")'),('pd.writePDB(output_pdb_file, pdb)','pd.writePDB(str(output_pdb_file), pdb)')]:
  if new not in s:
   if old not in s:raise ValueError('Unexpected Caretta source')
   s=s.replace(old,new)
 helper.write_text(s)
 print('Caretta IO-only compatibility patch applied')
