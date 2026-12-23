"""Exact finite checks of conditional mark selection under sampled-token confidence."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from random import Random
from math import comb
O=F(1);Z=F(0)
def norm(a):
    t=sum(a);assert t>0
    return tuple(v/t for v in a)
def mul(a,b):
    c=[Z]*(len(a)+len(b)-1)
    for i,v in enumerate(a):
        for j,w in enumerate(b):c[i+j]+=v*w
    return c
def power(w,n):return [comb(n,k)*(1-w)**(n-k)*w**k for k in range(n+1)]
def moment(s,w,n):
    a=[power(v,n) for v in w]
    return [sum(p*t for p,t in zip(s,c)) for c in zip(*a)]
def latent(s):
    for y in product(*(range(len(p)) for p in s)):
        a=O
        for p,v in zip(s,y):a*=p[v]
        if a:yield y,a
def select(s,w):
    r=Counter()
    for y,p in latent(s):
        weights=norm([a[v] for a,v in zip(w,y)])
        for i,v in enumerate(y):r[i,v]+=p*weights[i]
    assert sum(r.values())==1
    return r
def bits(s,w,n):
    """Independent enumeration of attempted occurrences and tie selection."""
    r=Counter();fail=Z
    entries=[i for i,m in enumerate(n) for _ in range(m)]
    for y,a in latent(s):
        for b in product((0,1),repeat=len(entries)):
            q=a;k=sum(b)
            for i,h in zip(entries,b):
                p=w[i][y[i]];q*=p if h else 1-p
            if not q:continue
            if not k:fail+=q;continue
            for i,h in zip(entries,b):
                if h:r[i,y[i]]+=q/k
    return r,fail
def marginal(s,w,n):
    moments=[moment(a,b,m) for a,b,m in zip(s,w,n)]
    fail=O;post=[]
    for a,b,m,p in zip(s,w,n,moments):
        fail*=p[0]
        post.append(norm([h*(1-u)**m for h,u in zip(a,b)]) if p[0] else a)
    hit=Counter()
    for i,m in enumerate(n):
        if not m:continue
        others=[O]
        for j,p in enumerate(moments):
            if i!=j:others=mul(others,p)
        for v,(a,b) in enumerate(zip(s[i],w[i])):
            q=mul(others,power(b,m-1))
            h=sum(t/(k+1) for k,t in enumerate(q))
            hit[i,v]=a*m*b*h
    assert sum(hit.values())+fail==1
    return hit,fail,post
def counts(m,k):
    c=Counter()
    for row in product(range(m),repeat=k):c[tuple(row.count(i) for i in range(m))]+=1
    for n,x in c.items():yield n,F(x,m**k)
def tv(a,b):return sum(abs(a[k]-b[k]) for k in a.keys()|b.keys())/2
def check(s,w,k):
    baseline=select(s,w)
    out=Counter();bad=Counter();avg=Counter()
    calls=0
    for n,q in counts(len(s),k):
        hit,fail,post=marginal(s,w,n)
        r,z=bits(s,w,n)
        assert hit==r and fail==z
        tail=select(post,w) if fail else Counter()
        for y in baseline.keys()|hit.keys()|tail.keys():
            out[y]+=q*(hit[y]+fail*tail[y])
            bad[y]+=q*(hit[y]+fail*baseline[y])
        calls+=1
    for i,a in enumerate(s):
        for v,p in enumerate(a):avg[i,v]=p*w[i][v]
    z=sum(avg.values())
    for y in avg:avg[y]/=z
    assert tv(out,baseline)==0,(s,w,out,baseline)
    return calls,tv(bad,baseline),tv(avg,baseline)
def main():
    rng=Random(44711)
    for m,v,k,models in [(2,2,1,48),(2,2,4,48),(3,2,3,36),(3,3,2,24),(4,2,3,20)]:
        cc=miss=naive=0;worst=Z;uncond=Z
        for j in range(models):
            def row():return norm([F(rng.randint(1,7)) for i in range(v)])
            s=[row() for i in range(m)]
            w=[row() for i in range(m)] if j%3==0 else s if j%3==1 else [tuple(F(rng.randint(1,8),8) for y in range(v)) for i in range(m)]
            calls,a,b=check(s,w,k)
            cc+=calls;miss+=int(a>0);naive+=int(b>0);worst=max(worst,a);uncond=max(uncond,b)
        print(m,v,k,models,cc,'ok','unmodified fallback errors',miss,float(worst),'expectation only errors',naive,float(uncond),flush=True)
if __name__=='__main__':main()
