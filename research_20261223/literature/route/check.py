from pathlib import Path
import csv
from collections import defaultdict, Counter
def counts(name):
    return list(csv.DictReader(Path(name).open()))
def agg(data,keys):
    return Counter({k:sum(int(s[k]) for s in data) for k in keys.split()})
base=counts("redirects.csv")
vic=counts("victims.csv")
is_late=lambda r:r['kind'] not in ('flow','gap')
totals=defaultdict(Counter)
for r in base:
    totals[(r['name'],r['layout'],r['high'],str(int(is_late(r))))]+=agg([r],'miss ihit')
for r in vic:
    assert totals[(r['name'],'base',r['high'],r['late'])]==agg([r],'miss ihit')
    assert int(r['same'])<=int(r['represented_hit'])<=int(r['represented'])<=int(r['miss'])
for r in counts("../../interactions/server/short.csv"):
    lay={'base':'base','huge_kernel':'huge_hi','huge_all':'huge'}.get(r['layout'])
    if lay and r['type']=='i' and r['mode']=='lru':
        s=sum(totals[(r['program'],lay,str(int(r['origin']=='high')),l)]['miss'] for l in ('0','1'))
        assert s==int(r['l1']),(r['program'],lay,s,r['l1'])
for lay in ('base','wide','huge_hi','huge'):
    p=[r for r in base if r['layout']==lay]
    print(lay,'all',agg(p,'miss ihit cold'))
    late=[r for r in p if is_late(r)]
    print(lay,'late',agg(late,'miss ihit pred_pg pg1 line1 pg4 line4 pg8 line8 page_only4 immediate'))
    if lay=='base':
        for k in ('btb','dir','ind','ret','direct'):
            print('  ',k,agg([r for r in late if r['kind']==k],'miss ihit pg4 line4 page_only4 immediate'))
for l in ('both','1'):
    s=[r for r in vic if l=='both' or r['late']==l]
    print('v',l,agg([r for r in s if r['kind']=='any' and r['entries']=='8'],'miss ihit any'))
    print('capacity full first last latest_same any')
    for cap in sorted(set(int(r['entries']) for r in s)):
        t=[r for r in s if r['entries']==str(cap)]
        print(cap,*[sum(int(r['represented' if k!='same' else 'same']) for r in t if r['kind']==('last' if k=='same' else k)) for k in ('full','first','last','same','any')])
