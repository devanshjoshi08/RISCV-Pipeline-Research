from statistics import median as med
from collections import defaultdict,Counter
import csv,sys
data=defaultdict(dict);tags=Counter()
stable='--stable' in sys.argv
for f in sys.argv[1:]:
    if f.startswith('--'):continue
    for r in csv.DictReader(open(f)):
        t,g,d,w,q,p,a,h,c,*ids=r.values()
        tags[tuple(int(x)>>12 for x in ids)]+=1
        if stable:
            if ids[::2]!=ids[1::2]or any(int(x)>>12!=1 for x in ids):continue
        data[int(p),int(d),q,int(w),int(g)][f,t]=tuple(map(float,(a,h,c)))
print('clusters',tags.most_common(5))
print('cases',sum(map(len,data.values())),'coverage under .95',sum(y[2]<.95 for k,z in data.items()for y in z.values()))
dst=sorted({k[1]for k in data})
waits=sorted({k[3]for k in data})
print('Difference +8 minus +64 within seed and trial, ns. Nop row shows absolute +64 baseline')
print('P D op C waits',*waits)
def diff(p,d,q,w,k=0):
    a=data[p,d,q,w,8]
    b=data[p,d,q,w,64]
    return [a[i][k]-b[i][k]for i in a.keys()&b.keys()]
for p in (480,0):
  for d in dst:
    for q in ('nop','read','L1','L2','own'):
        v=[]
        for w in waits:
            pairs=diff(p,d,q,w)
            if q=='nop':pairs=[t[0]for t in data[p,d,q,w,64].values()]
            v.append(round(med(pairs)) if pairs else '.')
        print(p,d,q,*v)
print('subsets median delta ns, first hit pp, positive>10, negative<−10, samples')
for p in (480,0):
    for d in dst:
        for q in ('read','L1','L2','own','nop'):
            for lo,hi in ((0,32),(192,320)):
                z=[a for w in waits if lo<=w<=hi for a in diff(p,d,q,w)]
                x=[a for w in waits if lo<=w<=hi for a in diff(p,d,q,w,1)]
                print('pair',p,d,q,lo,round(med(z),2),round(100*med(x),2),sum(i>10 for i in z),sum(i< -10 for i in z),len(z))
