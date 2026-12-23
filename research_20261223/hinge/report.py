import csv,statistics as S,sys
from collections import defaultdict
by=defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1])):
    x,k,j,v=r['mode'],int(r['adds']),int(r['trial']),float(r['ns'])
    assert (j,k)not in by[x]
    by[x][j,k]=v
m=S.median
print('kind base adds→',*[j for j in sorted({k for t,k in next(iter(by.values()))})],'differences_to_zero')
for x,t in sorted(by.items()):
    trials=sorted(set(a for a,k in t));keys=sorted(set(k for a,k in t))
    baseline=m([t[a,0]for a in trials])
    out=[m([t[a,k]-t[a,0]for a in trials])for k in keys]
    print(x,round(baseline,1),*[round(v,1)for v in out])
