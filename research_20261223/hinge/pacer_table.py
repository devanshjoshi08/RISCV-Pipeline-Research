from collections import defaultdict,Counter
from statistics import median as med,geometric_mean as gm
import sys,csv
rows=defaultdict(list)
tags=Counter()
for name in sys.argv[1:]:
    for z in csv.DictReader(open(name)):
        seed,lg,t,layout,n,tail,p,h,w,ns,*cpu=z.values()
        tags[tuple(int(s)>>12 for s in cpu)]+=1
        rows[int(lg),int(n),int(tail),int(p)].append(tuple(map(float,(ns,h,w))))
m={k:tuple(med(a)for a in zip(*v))for k,v in rows.items()}
print('clusters',tags.most_common(4))
for lg in sorted({k[0]for k in rows}):
    print('lg',lg)
    print('steps plain yield exp adaptive(hitrate,wait) noDSB(hit,wait) bestfixed_ns delay hit bestServer_ns tail bestjoint_ns tail')
    ratios=defaultdict(list)
    for n in sorted({k[1]for k in rows if k[0]==lg}):
        d={key[2:]:v for key,v in m.items()if key[:2]==(lg,n)}
        times=lambda p:d[-1,p][0]
        best=min((v[0],p,v[1])for (t,p),v in d.items()if p>=0 and t==-1)
        server=min((v[0],t)for(t,p),v in d.items()if p==-1)
        joint=min((v[0],t)for(t,p),v in d.items()if p==-2)
        print(n,*[round(v,2)for v in (times(-1),times(-4),times(-5),*d[-1,-2],*d[-1,-3],*best,*server,*joint)])
        base=min(times(p)for p in (-1,-4,-5))
        for p in (-2,-3):
            ratios[p].append(base/times(p))
        ratios['fixedoracle'].append(base/best[0])
        ratios['serveroracle'].append(base/server[0])
        ratios['jointoracle'].append(base/joint[0])
    print('geomean best conventional / policy',{k:round(gm(v),4)for k,v in ratios.items()})
