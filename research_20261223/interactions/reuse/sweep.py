"""Deterministic support and latent-row stress suite. Run with assertions."""
from verify import Enumeration,F,normalize,Counter,binary
from random import Random
from itertools import product
import csv,sys

def prefixes(A,L):
    return [h for i in range(L) for h in product(range(A),repeat=i)]
def exhaustive():
    H=prefixes(2,2)
    D=[binary(dict(zip(H,v))) for v in product((F(0),F(1,2),F(1)),repeat=len(H))]
    yield from product(D,D)
def seeded(R,A,L,N,positive):
    H=prefixes(A,L)
    def row():
        while True:
            v=[R.randint(int(positive),4) for _ in range(A)]
            if any(v):return normalize(v)
    for i in range(N):
        P={h:row() for h in H};Q={h:row() for h in H}
        if i%7==0:Q=P.copy()
        elif i%7==1:
            for h in H:
                if len(h)%2:Q[h]=P[h]
        yield P,Q
def spike(A,v,e):
    return tuple(1-(A-1)*e if x==v else e for x in range(A))
def shift(A,L,e=F(0)):
    P={};Q={};uniform=(F(1,A),)*A
    for h in prefixes(A,L):
        if not h:P[h]=spike(A,0,e);Q[h]=spike(A,1,e)
        else:
            Q[h]=uniform
            P[h]=spike(A,0,e) if len(h)==1 else spike(A,h[-1],e) if h[0]==1 else uniform
    return P,Q
def report_shift():
    for A,L in [(2,3),(3,4),(2,6)]:
        for eps in (F(0),F(1,1000)):
            P,Q=shift(A,L,eps)
            e=Enumeration(P,Q,L,L,show=True).run()
            h,state,obs,mix,a,b=next(x for x in e.results if x[0]==((0,(0,)),))
            norm=sum(state.values())
            local=[sum(w for (i,_),w in a.items() if i==j)/norm for j in range(1,L)]
            opt=[sum(w for (i,_),w in b.items() if i==j)/norm for j in range(1,L)]
            if not eps:
                assert local==[F(1,A**j) for j in range(L-1)]
                assert opt==[1]*(L-1)
            print(A,L,eps,'tv',e.tv,'root cut',norm,'local',*[round(float(x),8) for x in local],'marginal',*[round(float(x),8) for x in opt],flush=True)
def report_sweep():
    assert __debug__
    R=Random(78532347)
    modes=('recycle','redraft','standard','blind','rebased')
    out=csv.writer(sys.stdout,lineterminator='\n')
    fields=['models','wave_histories','paths','reused','reused_full_fail','causal_fail','marginal_gap','models_with_gap','models_with_error','max_depth']
    out.writerow(['case','A','L','K','bonus','mode',*fields,'max_tv'])
    configs=[
       ('exhaustive',2,2,2,False,729,False),
       ('sparse',2,3,3,False,384,False),
       ('dense',2,3,3,True,384,True),
       ('sparse',3,3,3,False,96,False),
       ('dense',3,4,3,True,72,True),
       ('sparse',2,6,2,True,64,False),
       ('dense',2,5,3,False,72,True),
       ('sparse',2,6,4,True,32,False)]
    for case,A,L,K,bonus,N,pos in configs:
        active=modes if pos else modes[:-1];tabs={m:Counter() for m in active}
        data=exhaustive() if case=='exhaustive' else seeded(R,A,L,N,pos)
        for P,Q in data:
            for mode,t in tabs.items():
                e=Enumeration(P,Q,L,K,bonus,mode).run()
                t.update(e.stats);t['models']+=1
                t['models_with_gap']+=int(e.gap>0)
                t['models_with_error']+=int(e.tv>0)
                t['max_tv']=max(t['max_tv'],e.tv)
                t['max_depth']=max(t['max_depth'],e.stats['depth'])
        for mode,t in tabs.items():
            assert t['models']==N
            out.writerow([case,A,L,K,int(bonus),mode,*[t[f] for f in fields],'%.9g'%t['max_tv']])
        sys.stdout.flush()
if __name__=='__main__':
    if '--shift' in sys.argv:report_shift()
    else:report_sweep()
