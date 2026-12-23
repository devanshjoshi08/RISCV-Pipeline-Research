"""Small exact validation of the distribution-only homogeneous frontier."""
from fractions import Fraction as F
from itertools import permutations,combinations,product
from math import prod,comb,perm
from collections import Counter
from random import Random
from functools import lru_cache
@lru_cache(None)
def bound(m,r,d,a):
    return min((prod(F(m-k-j)*a/((m-k-j)*a+k) for j in range(d))*F(comb(m,r),comb(m-k,r)),k) for k in range(m-r+1))
def truth(w,o):
    z=sum(w);p=F(1)
    for i in o:
        p*=w[i]/z;z-=w[i]
    return p
def early(w,o,r,a):
    m=len(w);d=len(o);k=sum(x>a for x in w)
    if m-k<r or any(w[i]>a for i in o):return F(0)
    b,k0=bound(m,r,d,a)
    return b*F(comb(m-k-d,r-d),comb(m-d,r-d))*prod(w[i]/a for i in o)/perm(m,d)
def test(m,r,d,a,w):
    b,k=bound(m,r,d,a)
    out=Counter()
    for h in combinations(range(m),r):
        if all(w[i]<=a for i in h):
            for o in permutations(h,d):
                out[o]+=b*prod(w[i]/a for i in o)/(comb(m,r)*perm(r,d))
    oracle={o:truth(w,o)for o in permutations(range(m),d)}
    assert sum(oracle.values())==1
    spent=sum(out.values())
    tail={o:p-early(w,o,r,a) for o,p in oracle.items()}
    assert min(tail.values())>=0 and sum(tail.values())==1-spent
    assert all(out[o]+tail[o]==p for o,p in oracle.items())
    if all(x==a for x in w):assert spent==b
    bias=sum(abs(out[o]-spent*p) for o,p in oracle.items())/2
    return len(oracle),int(bias>0),bias
def small():
    rng=Random(3321);cases=ordered=bad=0;worst=F(0)
    for m in range(2,8):
        for r in range(1,m+1):
            for d in range(1,min(3,r)+1):
                for a in (F(1,16),F(1,4),F(2,3),F(1)):
                    b,_=bound(m,r,d,a)
                    if d==1:assert (b==1)==(a>=F(m-r,r*(m-1)))
                    for w in ((a,)*m,(a/2,)*m,tuple([F(1)]+[a]*(m-1)),tuple(rng.choice([F(1),a,a/2,F(1,17)])for _ in range(m))):
                        n,t,u=test(m,r,d,a,w)
                        cases+=1;ordered+=n;bad+=t;worst=max(worst,u)
    print('cases',cases,'ordered events',ordered,'wrong ordinary fallback',bad,'worst tv',worst,float(worst))
if __name__=='__main__':small()
