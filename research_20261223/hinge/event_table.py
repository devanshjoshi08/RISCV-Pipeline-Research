from statistics import median as med,mean
from collections import defaultdict,Counter
import csv,sys
data=defaultdict(dict);tags=Counter()
stable='--stable'in sys.argv
for name in sys.argv[1:]:
  if name.startswith('--'):continue
  for row in csv.DictReader(open(name)):
    t,m,d,w,q,p,s,ns,c,*more=row.values()
    ids=more[:6];tag=tuple(int(x)>>12 for x in ids)
    tags[tag]+=1
    if stable and (ids[::2]!=ids[1::2]or min(tag)!=1 or max(tag)!=1 or float(c)<.95):continue
    y=list(map(float,more[6:]))
    assert len(y)==24
    data[int(s),int(p),int(d),q,int(w),int(m)][name,t]=[float(ns),float(c),y[:8],y[8:16],y[16:]]
print('total',sum(tags.values()),'used',sum(len(x)for x in data.values()),'cluster tags',tags.most_common(2))
def pull(s,p,d,q,ws,m):
    return [v for w in ws for v in data[s,p,d,q,w,m].values()]
def profile(v,k):
    z=[r[k]for r in v]
    return [med(a[i]-mean(a[2:7])for a in z)for i in range(8)]
def fmt(x):return ','.join(str(round(z,1))for z in x)
delays=[0,16,32]
print('single near pulse every eight. Aligned phase difference vs phases 2…6 in ns, first success pp, extra poll count. Plain/one/full absolute ns from unstamped.')
for p in (480,0):
  for d in [144,216,240,256,-216]:
    for q in ['read','L1','own','L2','nop']:
        t=pull(1,p,d,q,delays,1);v=pull(0,p,d,q,delays,1)
        if not t or not v:continue
        tm=profile(t,4);hm=profile(v,2);pm=profile(v,3)
        print(p,d,q,len(t),len(v),fmt(tm),fmt([100*x for x in hm]),fmt(pm),*[round(med(z[0]for z in pull(0,p,d,q,delays,m)),2)for m in [0,1,255]])
print('response shapes, individually stamped requests averaged over cells via median')
for p,d,q in ((480,240,'read'),(480,240,'L1'),(480,240,'own'),(0,216,'own'),(480,144,'read')):
  for m in [0,1,17,51,23,254,255]:
    z=pull(1,p,d,q,delays,m)
    print('phase',p,d,q,m,fmt([med(x[4][k]for x in z)for k in range(8)]))
print('delay dependence of primary pulses. Phase0 timing delta, first hits pp, spins using same conventions')
for p,d,q in ((480,240,'read'),(480,240,'L1'),(480,240,'own'),(0,216,'own')):
  for w in (0,16,32,64,160):
    a=pull(1,p,d,q,[w],1);b=pull(0,p,d,q,[w],1)
    print('delay',p,d,q,w,round(profile(a,4)[0],2),round(profile(b,2)[0]*100,1),round(profile(b,3)[0],2))
