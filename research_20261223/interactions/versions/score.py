from pathlib import Path
from collections import Counter,defaultdict
import csv,statistics as s
here=Path(__file__).resolve().parent
reference={(r['name'],r['kb']):r for r in csv.DictReader((here.parents[1]/'frontier/writes/first.csv').open())}
z=defaultdict(list)
for r in csv.DictReader((here/'old.csv').open()):
    n,k=r.pop('name'),r.pop('kb');t=reference[n,k]
    for m,b in [('miss','misses'),('rfo','rfo'),('evicted','evicted'),('dirty','dirty'),('silent','silent'),('restored','restored'),('bytes','netbytes'),('sectors','netSec'),('unknown','unseen'),('badread','badread')]:
        assert r[m]==t[b],(n,k,m,b,r[m],t[b])
    q=Counter({m:int(v) for m,v in r.items()})
    assert q['transfers']==q['dirty']-q['silent']-q['restored'] and not q['badread']
    z[int(k)].append((n,q))
def score(q):
    def rate(a,b):return round(100*q[a]/max(1,q[b]),3)
    return dict(net=q['transfers'],extra=q['repeat'],perK=round(1000*q['repeat']/q['n'],5),percent=rate('repeat','transfers'),bytes=rate('repeatbyte','bytes'),sectors=rate('repeatsector','sectors'),two=rate('two','repeat'),fit64=rate('within64','repeat'),fit512=rate('within512','repeat'))
for k,rows in z.items():
    if k==32:
        for n,q in rows:print(n,score(q))
    print(k,'total',score(sum((q for n,q in rows),Counter())))
