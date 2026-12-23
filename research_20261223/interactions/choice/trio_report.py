from pathlib import Path
from statistics import median
from collections import defaultdict
import csv
here=Path(__file__).resolve().parent
for p in sorted(here.glob('trio*.csv')):
    with p.open()as f:rows=list(csv.DictReader(f))
    for name in sorted({r['graph']for r in rows}):
        q=[r for r in rows if r['graph']==name]
        assert len(set((r['sum'],r['bytes'])for r in q))==1
        print(p.name,name,[int(q[0][k])for k in ('firstmax','a1','a2','a3','b1','b2','b3')])
        t=defaultdict(dict)
        for r in q:t[r['mode'],int(r['unroll'])][int(r['round'])]=int(r['ns'])/int(r['n'])
        print('U sel inc bit br selwins sel/inc quartiles')
        for u in (1,2,4,0):
            if not t['sel',u]: continue
            ratio=sorted(t['sel',u][i]/t['inc',u][i]for i in range(25))
            print(u,*[round(median(t[m,u].values()),3)for m in ['sel','inc','bit','br']],sum(x<1 for x in ratio),*(round(ratio[i],3)for i in (6,12,18)))
