"""Equal-case miss effects and a sensitivity bound, never a simulated IPC estimate."""
from summarize import rows,gain
from holdout import recommended,dataset
from statistics import mean,median
import collections,sys,csv
def floor(a):
    mac=a['m']*a['n']*a['k']
    # Ideal 6 macro/cycle front end, 8 FP32 MAC/cycle, 32 B/cycle operand load bandwidth.
    # Omits stack and output reads, dependency stalls and issue-port restrictions.
    return max(a['inst']/6,mac/8,mac*(4 if a['order'] else 8)/32)
def pressure(a):
    return a['traffic']*64/floor(a)
def bound(a,bw):return max(floor(a),a['traffic']*64/bw)
def cases(path):
    p=collections.defaultdict(dict)
    for r in rows(path):
        a=r['lru'];p[a['kb'],a['order'],a['m'],a['n'],a['k'],a['woff']][a['nr']]=r
    if 'holdout' in path:assert sum(map(len,p.values()))==2*len(list(dataset()))
    for (cap,h,m,n,k,align),configs in p.items():
        nb=recommended(k,2 if h else 4,cap)
        yield cap,h,m,n,k,align,nb,configs[16],configs[nb]
def score(path):
    results=list(cases(path))
    for cap in (32,64):
        print(cap,'KiB')
        for h in (0,1,-1):
            sub=[r for r in results if r[0]==cap and (r[1]==h or h<0)]
            print('half',h,len(sub),'cases','Δinst%',round(mean(100*(b['lru']['inst']/a['lru']['inst']-1) for *_,a,b in sub),2))
            print('block policy miss_mean% miss_median% miss_pooled% traffic_mean% BWpeak B16% B32%')
            for ix,pol in ((-2,'lru'),(-2,'stream16'),(-2,'byte16'),(-2,'phg32off'),(-2,'opt'),(-1,'lru'),(-1,'byte16'),(-1,'phg32off')):
                pairs=[(x[-2]['lru'],x[ix][pol]) for x in sub]
                delta=[100*(1-b['cost']/a['cost']) for a,b in pairs]
                print('base' if ix==-2 else 'sw',pol,
                   *[round(z,2) for z in (
                     mean(delta),median(delta),100*(1-sum(b['cost'] for a,b in pairs)/sum(a['cost'] for a,b in pairs)),
                     mean(100*(1-b['traffic']/a['traffic']) for a,b in pairs),max(pressure(b) for a,b in pairs),
                     *(mean(100*(1-bound(b,bw)/bound(a,bw)) for a,b in pairs) for bw in (16,32)))])
            for pa,pb in [('byte16','lru'),('byte16','phg32off')]:
                dx=[gain(b,pa,pb) for *_,a,b in sub]
                print('sw incremental',pa,pb,'mean% median% max% wins losses',round(mean(dx),3),round(median(dx),3),round(max(dx),2),sum(x>1 for x in dx),sum(x< -1 for x in dx))
if __name__=='__main__':
 for p in sys.argv[1:]:score(p)
