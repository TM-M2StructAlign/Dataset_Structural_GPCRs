"""Python 3.10+. Run with a path to the historical checkout."""
import sys,csv,re,hashlib,ast
from pathlib import Path
from collections import defaultdict,Counter
root=Path(sys.argv[1])
base=Path(__file__).resolve().parent
db=root/'GPCRdb'
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def save(n,fields,rows):
 with (base/n).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def fasta(p):
 d={}
 for block in p.read_text().split('>')[1:]:
  h,*lines=block.splitlines();k=h.split()[0];s=''.join(lines).upper()
  assert k.endswith('_human') and k not in d and re.fullmatch('[ACDEFGHIKLMNPQRSTVWY]+',s),k
  d[k]=s
 return d
models={};states=defaultdict(list)
for r in csv.reader((base/'models.tsv').open(),delimiter='\t'):
 k,c,f,g,state,date,line=r
 assert models.setdefault(k,(c,f,g))==(c,f,g) and state not in states[k],k
 states[k].append(state)
pages={k:(f,s) for k,f,s in csv.reader((base/'pages.tsv').open(),delimiter='\t')}
lists={a.lower():b.split(',') for a,b in re.findall(r'(Class\w+)\s+([^\s]+)',(db/'List19Proteins.txt').read_text(),re.I)}
code=ast.parse((root/'scripts/downloadmsareferences_19.py').read_text())
fixed=next(ast.literal_eval(n.value) for n in code.body if isinstance(n,ast.Assign) and n.targets[0].id=='CLASSES')
summary={r[1]:list(map(int,r[2:])) for r in list(csv.reader((db/'sequences/dataset_summary.csv').open()))[1:]}
hist={};groups=[];sub=[];panels=defaultdict(dict)
for name,slug in zip('A_001 A_002 A_003 A_004 B1 B2 C F T2'.split(),'001_001 001_002 001_003 001_004 002 003 004 006 009'.split()):
 group='class'+name
 p=db/'sequences/fasta'/f'{group}.fasta';d=fasta(p);lens=list(map(len,d.values()))
 assert summary[slug]==[len(d),min(lens),max(lens)]
 red=p.with_name(group+'_19.fasta');small=fasta(red) if red.exists() else {}
 assert all(d[k]==v for k,v in small.items())
 tests=[list(small)==x for x in [list(d)[:19],lists.get(group.lower()),fixed.get(group,'').split(',')]] if small else ['NA']*3
 groups.append([group,slug,len(d),min(lens),max(lens),len(small),*tests])
 for i,(k,s) in enumerate(d.items(),1):
  assert k not in hist
  hist[k]=(group,i,len(s),sha(s),int(k in small));panels[group][k]=s
 fam=lambda k:models.get(k,('','unmatched',''))[1]
 for f,n in Counter(map(fam,d)).items():sub.append([group,f,n,sum(fam(k)==f for k in small) if small else 'NA'])
assert len(hist)==284 and sum(r[5] for r in groups)==133
save('historical.csv','panel slug n min max reduced_n first19_order list_order script_order',groups)
save('representation.csv','panel model_family full reduced',sub)
alias={'crfr1_human':'crhr1_human','crfr2_human':'crhr2_human','gp158_human':'mglyr_human'}
rows=[];counts=Counter()
for k in sorted((set(models)-set(alias.values()))|set(hist)):
 j=alias.get(k,k);c,f,g=models.get(j,('','',''));family,s=pages.get(j,('',''))
 group,pos,n,h,red=hist.get(k,('','','','',''))
 if group:
  status='baseline' if k in models else 'check_identifier_or_model'
 elif family and c=='A':
  status='candidate';counts[family]+=1;panels[family.replace(' ','_')][k]=s
 elif c=='A' and f=='Orphan':status='review_orphan'
 else:status='review_scope'
 rows.append([k,group,pos,n,h,red,j if j in models else '',c,f,g,'+'.join(sorted(states[j])),family,len(s) or '',sha(s) if s else '',(h==sha(s)) if h and s else '',status])
 if group and k not in models:print(k,j,n,len(s),h==sha(s))
save('manifest.csv','id historical_panel order aa sha256 in_reduced model_id model_class model_family gene listed_states page_group page_aa page_sha256 sequence_equal disposition',rows)
print(groups,counts,Counter(r[-1] for r in rows))
assert len(counts)==6 and sum(counts.values())==32
out=base/'pilot';out.mkdir(exist_ok=True)
for group,d in panels.items():
 p=out/(group+'.fasta')
 p.write_text(''.join(f'>{k}\n{s}\n' for k,s in d.items()))
 assert fasta(p)==d
assert set(out.iterdir())=={out/(g+'.fasta') for g in panels} and not list(out.glob('*_19*'))
ids=[k for d in panels.values() for k in d];assert len(set(ids))==len(ids)==316
assert len({sha(s) for d in panels.values() for s in d.values()})==316
