#!/usr/bin/env python3
"""Audit GPCRdb state-specific model availability and full-chain/TM identity.
Run with Python 3, lxml; input: manifest.csv, numbered_residue_map.csv,
catalog.html (GPCRdb receptor model catalog). Downloads are cached as ZIPs.
No state is inferred from pLDDT or a single distance.
"""
import csv, hashlib, io, json, math, re, sys, time, urllib.request, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from lxml import html

ROOT=Path(sys.argv[1] if len(sys.argv)>1 else '.')
BASE='https://gpcrdb.org'
aa=dict(zip('ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL'.split(),'ARNDCQEGHILKMFPSTWYV'))
def sha(b):return hashlib.sha256(b).hexdigest()
def read(name):return list(csv.DictReader((ROOT/name).open(newline='',encoding='utf-8')))
def write(name,rows):
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
seq=read('manifest.csv')
num=defaultdict(list)
alias=defaultdict(set)
for r in read('numbered_residue_map.csv'):
    alias[r['id']].add(r['gpcrdb_id'])
    if r['segment'] in {'TM'+str(x) for x in range(1,8)} and r['benchmark_position']:
        num[r['id']].append(r)
assert all(len(alias[r['id']])==1 for r in seq)
cat=defaultdict(dict)
for tr in html.parse(str(ROOT/'catalog.html')).xpath('//table[@id="homology_models"]//tr'):
    links=tr.xpath('.//a[starts-with(@href,"/structure/structure_models/receptor/")]/@href')
    if not links:continue
    m=re.search(r'/([^/]+)_(active|inactive)$',links[0])
    if not m:continue
    t=[' '.join(x.text_content().split()) for x in tr.xpath('.//td')]
    date=next((x for x in t if re.fullmatch(r'\d{4}-\d{2}-\d{2}',x)),'')
    method=next((x for x in t if x.startswith('AlphaFold')),'')
    cat[m[1]][m[2]]=(BASE+links[0]+'_full/download_pdb',method,date)
priority={'adrb1_human','mchr1_human','npy4r_human','fshr_human','tshr_human','oxer1_human','celr1_human','celr2_human','celr3_human','agrg4_human','agrv1_human','opsr_human','crfr2_human','gp158_human'}
seq.sort(key=lambda r:(r['id'] not in priority,r['panel'],r['id']))
jobs=[]; availability=[]
for r in seq:
    i=r['id'];g=next(iter(alias[i])); c=cat[g]
    availability.append(dict(panel=r['panel'],id=i,gpcrdb_id=g,active_url=c.get('active',('','',''))[0],inactive_url=c.get('inactive',('','',''))[0],catalog_status='both' if len(c)==2 else next(iter(c),'none')))
    for state,v in c.items():jobs.append((r,g,state,v))
write('catalog_availability.csv',availability)

def fetch(j):
    r,g,state,(url,method,date)=j;i=r['id'];p=ROOT/'zips'/f'{g}_{state}.zip';p.parent.mkdir(exist_ok=True)
    out=dict(panel=r['panel'],id=i,gpcrdb_id=g,state=state,method=method,model_date=date,url=url,archive_sha256='',pdb_sha256='',chain='A',benchmark_aa=r['aa'],ca_aa='',full_sequence_match='',numbered_tm_total=len(num[i]),numbered_tm_matching='',all_seven_tm='',tm_confidence_mean='',d_2x46_6x37='',d_2x44_6x31='',d_3x50_6x34='',d_3x50_6x30='',result='',error='')
    try:
        if p.exists():data=p.read_bytes()
        else:
            last=None
            for attempt in range(2):
                try:
                    req=urllib.request.Request(url,headers={'User-Agent':'GPCR-structural-benchmark/2.0 (state audit)'})
                    with urllib.request.urlopen(req,timeout=30) as resp:data=resp.read()
                    break
                except Exception as e:last=e;time.sleep(1)
            else:raise last
            # Store only valid archive.
            if not zipfile.is_zipfile(io.BytesIO(data)):raise ValueError('not ZIP')
            p.write_bytes(data)
        out['archive_sha256']=sha(data)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=[n for n in z.namelist() if n.lower().endswith('.pdb')]
            if len(names)!=1:raise ValueError('expected one PDB')
            pdb=z.read(names[0]).replace(b'\r\n',b'\n')
        out['pdb_sha256']=sha(pdb)
        ca={};carbonyl={}
        for l in pdb.decode('ascii').splitlines():
            if not l.startswith('ATOM  ') or l[21]!='A' or l[16] not in ' A' or l[26]!=' ':continue
            atom=l[12:16].strip()
            if atom not in ('CA','C'):continue
            n=int(l[22:26]); a=aa.get(l[17:20],'X')
            if atom=='CA':
                if n in ca:raise ValueError('duplicate CA position')
                ca[n]=(a,tuple(float(l[k:k+8]) for k in (30,38,46)))
            else:carbonyl[n]=float(l[60:66])
        out['ca_aa']=len(ca)
        seqbytes=''.join(x[0] for n,x in sorted(ca.items())).encode()
        exact=len(ca)==int(r['aa']) and set(ca)==set(range(1,int(r['aa'])+1)) and sha(seqbytes)==r['sha256']
        out['full_sequence_match']=int(exact)
        good=[];gn={}
        for n in num[i]:
            k=int(n['benchmark_position'])
            if k in ca and ca[k][0]==n['aa']:
                good.append((k,n));gn[re.sub(r'^(\d+)\.\d+x', r'\1x', n['generic_number'])]=ca[k][1]
        out['numbered_tm_matching']=len(good)
        out['all_seven_tm']=int({n['segment'] for k,n in good}=={'TM'+str(x) for x in range(1,8)})
        vals=[carbonyl[k] for k,n in good if k in carbonyl]
        if vals:out['tm_confidence_mean']=round(sum(vals)/len(vals),3)
        for a,b in [('2x46','6x37'),('2x44','6x31'),('3x50','6x34'),('3x50','6x30')]:
            if a in gn and b in gn:out[f'd_{a}_{b}']=round(math.dist(gn[a],gn[b]),4)
        out['result']='exact_full_and_numbered_tm' if exact and num[i] and len(good)==len(num[i]) and out['all_seven_tm'] else 'hold_mapping'
    except Exception as e:out['result']='error';out['error']=str(e)[:180]
    return out

results=[]
with ThreadPoolExecutor(max_workers=16) as e:
    futures={e.submit(fetch,j):j for j in jobs}
    for f in as_completed(futures):
        results.append(f.result())
        if len(results)%20==0 or len(results)==len(jobs):
            print(f'{len(results)}/{len(jobs)} processed; exact {sum(r["result"]=="exact_full_and_numbered_tm" for r in results)}',flush=True)
            write('model_validation_partial.csv',sorted(results,key=lambda r:(r['panel'],r['id'],r['state'])))
write('model_validation.csv',sorted(results,key=lambda r:(r['panel'],r['id'],r['state'])))
