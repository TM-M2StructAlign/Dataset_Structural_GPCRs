#!/usr/bin/env python3
"""Conservative, reproducible state-label and geometry QC, NOT an experimental state classifier.
The 0.5 Å margin is descriptive and pre-specifies an exclusion screen; B/C/F use
their native scheme's GPCRdb TM6 descriptor, A additionally uses the two legacy
class-A diagnostic distances. T2 is held because no validated class-specific
criterion is established here. Output includes identical receptor sets per state.
"""
import csv, json, sys
from pathlib import Path
from collections import defaultdict,Counter
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
def rd(p):return list(csv.DictReader((root/p).open(newline='',encoding='utf-8')))
def wr(p,rows):
    with (root/p).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
models=defaultdict(dict)
for r in rd('model_validation.csv'):models[r['id']][r['state']]=r
a=rd('catalog_availability.csv'); holds={r['id']:r for r in rd('structure_holds.csv')}
experimental=defaultdict(list)
if (root/'structures.json').exists():
    for x in json.loads((root/'structures.json').read_text()):
        if x.get('species')=='Homo sapiens':
            experimental[(x['protein'],x['state'].lower())].append(x['pdb_code'])
rows=[];cohort=[];rescue=[]
for x in a:
    p,i,g=x['panel'],x['id'],x['gpcrdb_id'];m=models[i]
    res={s:m.get(s,{}).get('result','not_available') for s in ('active','inactive')}
    exact=all(v=='exact_full_and_numbered_tm' for v in res.values())
    if p=='classT2': keys=[]
    elif p=='classF':keys=['d_2x44_6x31']
    elif p in ('classB1','classB2','classC'):keys=['d_2x46_6x37']
    else:keys=['d_2x46_6x37','d_3x50_6x34','d_3x50_6x30']
    deltas=[]
    if exact:
        for k in keys:
            av=m['active'][k];iv=m['inactive'][k]
            if av and iv:deltas.append(float(av)-float(iv))
    if not exact:reason='hold_no_exact_pair'
    elif not keys:reason='hold_T2_no_class_specific_screen'
    elif len(deltas)!=len(keys):reason='hold_missing_geometry_sites'
    elif all(d>=0.5 for d in deltas):reason='pass_descriptive_geometry_screen'
    else:reason='hold_small_or_reversed_geometry'
    row=dict(panel=p,id=i,gpcrdb_id=g,catalog_status=x['catalog_status'],active_mapping=res['active'],inactive_mapping=res['inactive'],exact_pair=int(exact),geometry_keys=';'.join(keys),active_minus_inactive_angstrom=';'.join(f'{d:.4f}' for d in deltas),screen=reason,eligible_exploratory_source_labelled=int(reason.startswith('pass')),experimental_active_catalog=';'.join(experimental[g,'active']),experimental_inactive_catalog=';'.join(experimental[g,'inactive']),primary_structure_hold=holds.get(i,{}).get('decision',''))
    rows.append(row)
    if reason.startswith('pass'):
        for s in ('active','inactive'):
            y=m[s]
            cohort.append(dict(panel=p,id=i,state=s,source='GPCRdb_prediction',method=y['method'],model_date=y['model_date'],download_url=y['url'],archive_sha256=y['archive_sha256'],pdb_sha256=y['pdb_sha256'],chain=y['chain'],numbered_tm_ca=y['numbered_tm_matching'],tm_confidence_mean=y['tm_confidence_mean'],status='exploratory_label_and_geometry_screen_only'))
    if i in holds:
        if exact:decision='exact_full_length_alternative_both_states; historical primary retained; see geometry screen'
        elif i=='mchr1_human':decision='experimental 8WWK/8YNS; 222/228 shared numbered TM CA, partial constructs; control only'
        elif i=='agrv1_human':decision='no human state pair in catalog; primary isoform lacks numbered TM CA; sequence/reference only'
        else:decision='hold_no_exact_pair'
        rescue.append(dict(panel=p,id=i,original_hold=holds[i]['decision'],active_mapping=res['active'],inactive_mapping=res['inactive'],screen=reason,decision=decision))
wr('receptor_state_decisions.csv',rows);wr('state_matched_candidates.csv',cohort);wr('eleven_structural_holds.csv',rescue)
assert len(rows)==316 and len({r['id'] for r in rows})==316 and len(rescue)==11
assert {(r['panel'],r['id']) for r in cohort if r['state']=='active'}=={(r['panel'],r['id']) for r in cohort if r['state']=='inactive'}
print('catalog',Counter(r['catalog_status'] for r in rows));print('mapping',Counter(r['exact_pair'] for r in rows));print('screen',Counter(r['screen'] for r in rows));print('panels',Counter(r['panel'] for r in cohort if r['state']=='active'))
print('holds',[(r['id'],r['screen']) for r in rescue])
