"""Distribution of target rounds conditional on an autoregressive P trajectory."""
import csv,math
from collections import defaultdict
from pathlib import Path
from statistics import mean,stdev
D=Path(__file__).resolve().parent
H=32
def rows():
    out=defaultdict(dict)
    for r in csv.DictReader((D/'curves.csv').open()):
        key=r['panel'],r['draft'],int(r['lane'])
        out[key][int(r['t'])-8]=tuple(map(float,[r[k]for k in ['independent','joint','log_ratio']]))
    assert len(out)==320 and all(set(v)==set(range(H))for v in out.values())
    return out
def tail(seq,t,n):
    ind=joint=bv=1.;cum=0
    yield ind,joint,bv
    for j in range(t,t+n):
        a,b,r=seq[j]
        ind*=a;joint*=b;cum+=r
        bv=min(bv,math.exp(cum))
        assert -1e-12<=ind<=joint+1e-10 and joint<=bv+1e-10 and bv<=1
        yield ind,joint,bv
def verify(src):
    path=D.parent/'frontier/music/segments.csv'
    cnt=0;largest=0
    for r in csv.DictReader(path.open()):
        k=r['panel'],r['draft'],int(r['lane'])
        start=int(r['start'])-8;d=int(r['d'])
        a=list(tail(src[k],start,d))[-1]
        for x,key in zip(a,['ind','joint','bv']):
            v=float(r[key]);largest=max(largest,abs(v-x));cnt+=1
            assert abs(v-x)<1e-9,(k,x,v)
    print('segment comparison',cnt,largest)
def simulate(seq,k,mode):
    # Forward probability flow on visited starting positions. Charge K drafts
    # and K+1 target rows when possible, clip at the last needed bonus.
    start=[0.]*(H+1);start[0]=1
    calls=proposals=catch=corrections=full=outputs=0
    for t in range(H):
        n=min(k,H-t-1);p=start[t]
        if not p:continue
        calls+=p;proposals+=p*n
        surv=[x[mode]for x in tail(seq,t,n)]
        for j in range(n+1):
            v=surv[j]-(surv[j+1]if j<n else 0.)
            assert v>=-1e-12
            now=t+j+1
            mass=p*v
            start[now]+=mass;outputs+=mass*(j+1)
            if j<n:corrections+=mass
            elif n:
                full+=mass
                if now+1<H:catch+=mass
    assert abs(start[-1]-1)<1e-10 and abs(outputs-H)<1e-9
    return calls,proposals,catch,corrections,full
def main():
    source=rows();verify(source)
    tab=defaultdict(list)
    with (D/'lanes.csv').open('w')as f:
        w=csv.writer(f);w.writerow('panel draft lane k mode calls proposals catchup corrections full'.split())
        for (tag,d,lane),seq in source.items():
            for k in [1,2,3,4,6,8,12,16]:
                for m,name in enumerate(('ind','joint','bv')):
                    y=simulate(seq,k,m)
                    w.writerow([tag,d,lane,k,name,*y]);tab[tag,d,k,name].append(y)
    with (D/'rounds.csv').open('w')as f:
        w=csv.writer(f);w.writerow('panel draft k mode mean_calls se_calls mean_proposals catchup corrections full saving_calls paired_se positive break_even ideal_catchup cost60 charge60'.split())
        for (tag,d,k,name),v in sorted(tab.items()):
            assert len(v)==32
            c,n,a,r,q=map(mean,zip(*v))
            # Diagnostic cost ratio d/s=.60, zero verification surcharge.
            other=tab[tag,d,k,'joint'];diff=[y[0]-x[0]for x,y in zip(v,other)]
            w.writerow([tag,d,k,name,c,stdev(x[0]for x in v)/math.sqrt(len(v)),n,a,r,q,mean(diff),stdev(diff)/math.sqrt(len(v)),sum(z>1e-10 for z in diff),
                        (H-c)/(n+a),(H-c)/n,(c+.6*n)/H,(c+.6*(n+a))/H])
            if tag=='run'and d in ['w6','w8'] and k in [2,3,4,8]and name=='bv':
                print(tag,d,k,'calls %.3f vs joint %.3f, paired %.3f ± %.3f SE'%(c,c+mean(diff),mean(diff),stdev(diff)/math.sqrt(32)),
                      'draft ratio max %.3f..%.3f'%((H-c)/(n+a),(H-c)/n))
if __name__=='__main__':main()
