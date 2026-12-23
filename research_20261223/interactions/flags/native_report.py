from pathlib import Path
import csv,sys,random,statistics
from statistics import median
here=Path(__file__).resolve().parent
rng=random.Random(109)
def interval(pairs):
    xs=[a/b for a,b in pairs]
    sample=sorted(median(rng.choices(xs,k=len(xs)))for _ in range(1000))
    return tuple(round(x,5) for x in (median(xs),sample[24],sample[974]))
with (here/(sys.argv[1]if len(sys.argv)>1 else 'native.csv')).open()as f:rows=list(csv.DictReader(f))
d={}
for r in rows:
    k=r['mode'],int(r['parameter'])
    q=d.setdefault(k,{})
    assert int(r['round'])not in q
    q[int(r['round'])]=float(r['ns'])/float(r['iterations'])
assert len(rows)==41*(16+5*6)
for m in ['dataSel','oldSel','projSel','freeSel','dataAdc','oldAdc','projAdc','freeAdc']:
    a,b=[d[m,p]for p in (0,1)]
    print(m,*(round(median(q.values()),4)for q in (a,b)),interval([(a[i],b[i])for i in a]))
for p in (0,1,4,7,8):
    for m in ['lateBoth','projectZero','projectTwo','guardZero','guardTwo','freeBoth']:
        a,b=d[m,p],d['lateBoth',p]
        print(p,m,round(median(a.values()),4),interval([(a[i],b[i]) for i in a]))
