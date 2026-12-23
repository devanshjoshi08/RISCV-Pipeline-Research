from collections import defaultdict,Counter
from statistics import median as med
import sys,csv
rows=defaultdict(dict)
clusters=Counter()
for seed,path in enumerate(sys.argv[1:]):
    for z in csv.DictReader(open(path)):
        t,j,d,w,p,ns,s,h,o,r0,r1,s0,s1=z.values()
        tags=tuple(int(i)>>12 for i in (r0,r1,s0,s1))
        clusters[tags]+=1
        rows[int(j),int(d),int(w),p][seed,int(t)]=tuple(map(float,(ns,s,h,o)))
ws=sorted({k[2]for k in rows});ds=sorted({k[1]for k in rows});pulses=sorted({k[3]for k in rows})
mean={k:tuple(med(a)for a in zip(*v.values()))for k,v in rows.items()}
print('clusters',clusters.most_common(6))
for j in (0,1):
  for d in ds:
    print('addr',j,'lag',d,'waits',*ws)
    for p in ['none','ack','ack8','ack64','adj128','far512','acquire','L1','L2','owner','L1_64','L1_128']:
        def paired(w):
            base,alt=rows[j,d,w,'none'],rows[j,d,w,p]
            return med(alt[i][0]-base[i][0]for i in base.keys()&alt.keys())
        values=[mean[j,d,w,p][0]if p=='none'else paired(w)for w in ws]
        print(p,*map(round,values))
    for p,k,name in [('ack',3,'stale'),('ack',2,'final-hit'),('ack8',2,'final-hit'),('none',2,'final-hit')]:
        print(name,p,*[round(100*mean[j,d,w,p][k])for w in ws])
