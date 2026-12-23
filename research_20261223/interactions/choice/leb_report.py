from pathlib import Path
from statistics import median
from collections import defaultdict
import csv,sys
here=Path(__file__).resolve().parent
for p in sorted(here.glob((sys.argv[1]if len(sys.argv)>1 else 'leb')+'[0-9]*.csv')):
    with p.open()as f:rows=list(csv.DictReader(f))
    seen={}
    t=defaultdict(dict)
    assert len(rows)==23*18*4
    for r in rows:
        key=(r['mode'],int(r['unroll']),int(r['phase']))
        rid=int(r['round']);cs=r['sum'],r['bytes']
        assert seen.setdefault(rid,cs)==cs and rid not in t[key]
        t[key][rid]=int(r['ns'])/int(r['n'])
    print(p.name,'phase3 median ns/elem','sel','rev','inc','bit','adc','br','sel1-selU/sel1','sel_vs_inc')
    for u in [1,2,4]:
        at=lambda m:t[m,u,3]
        count=lambda m:sum(at(m)[j]<0.75*at('inc')[j]for j in at('inc'))
        print(u,*[round(median(at(m).values()),3)for m in ['sel','rev','inc','bit','adc','br']],round(100*median(1-at('sel')[j]/t['sel',1,3][j]for j in at('sel')),2),count('sel'),count('rev'))
