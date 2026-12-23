from collections import defaultdict,Counter
from statistics import median as med
import csv,sys
a=defaultdict(list);bins=Counter()
for name in sys.argv[1:]:
    for row in csv.DictReader(open(name)):
        t,i,d,w,ns,s,h,*rest=row.values()
        bins[tuple(int(x)>>12 for x in rest)]+=1
        a[int(i),int(w),int(d)].append(tuple(map(float,(ns,s,h))))
m={key:[med(v)for v in zip(*arr)]for key,arr in a.items()}
print('cluster tags',bins.most_common(5))
ws=sorted({w for i,w,d in m})
ds=sorted({d for i,w,d in m})
for i in (0,1,2):
    print('addr',i,'lag',*ds)
    for w in ws:
        print('w',w,*[round(m[i,w,d][0])for d in ds],'first_hit_pct',*[round(m[i,w,d][2]*100)for d in ds])
    if i<2:
        print('early_minus_final lag',*ds)
        for w in ws:print('w',w,*[round(m[i,w,d][0]-m[2,w,d][0])for d in ds])
