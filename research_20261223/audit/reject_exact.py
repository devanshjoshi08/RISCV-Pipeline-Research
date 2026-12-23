"""Independent rational sanity checks of the successive proposal grammar."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from functools import lru_cache
import csv,sys
def norm(x):
    y=sum(x)
    assert y>0
    return tuple(F(v,y) for v in x)
def step(p,q,k):
    n=len(p)
    nextp=norm([max(F(0),p[j]-q[j]) for j in range(n)])
    nextq=tuple(a if j!=k else F(0) for j,a in enumerate(q))
    assert not nextp[k]
    return nextp,nextq
@lru_cache(None)
def marginal(p,q,remain):
    if not remain or not sum(q):return p
    q=norm(q)
    out=[F(0)]*len(q)
    for k,proposal in enumerate(q):
        if not proposal:continue
        accepted=min(proposal,p[k]);out[k]+=accepted
        if accepted<proposal:
            dist=marginal(*step(p,q,k),remain-1)
            for i,t in enumerate(dist):out[i]+=(proposal-accepted)*t
    assert tuple(out)==p
    return tuple(out)
def verify(q,e,u,counts):
    n=len(e);w=len(u)
    p=norm(e);r=tuple(q)
    lam=L=soft=conditional=F(0)
    for k in range(w):
        qnorm=norm(r);key=F(e[k],q[k])
        assert conditional<=lam and L<=lam and soft<=lam
        assert not any(p[:k])
        assert all(qnorm[j]==F(q[j],sum(q[k:])) for j in range(k,n))
        assert p==norm([max(F(0),e[j]-lam*q[j]) if j>=k else F(0) for j in range(n)])
        def update(z,lo):return F(sum(max(z*q[j],lo[j]) for j in range(k,n)),sum(q[k:]))
        def cap(z,znext):return z*(1-u[k])+u[k]*znext
        true=update(lam,e)
        known=tuple(F(t if j<w else 0) for j,t in enumerate(e))
        low=tuple(t*F(9,10) for t in known)
        nextL=update(L,known);nextSoft=update(soft,low);nextConditional=update(conditional,known)
        assert nextL<=true and nextSoft<=true and nextConditional<=true
        hit=u[k]*qnorm[k]<p[k]
        assert hit==(key>cap(lam,true))
        deemed=key>cap(conditional,nextConditional)
        base=key>cap(L,nextL)
        interval=key*F(11,10)>cap(soft,nextSoft)
        assert not deemed or base
        counts['tested']+=1
        counts['tie']+=u[k]*qnorm[k]==p[k]
        counts['candidate_zero']+=not e[k]
        counts['unobserved_zero_q']+=q[-1]==0 and e[-1]!=0
        counts['plain_reject']+=not base
        counts['cond_reject']+=not deemed
        if hit:
            counts['accepted']+=1;counts['nonfirst']+=bool(k)
            assert base and deemed and interval
            return
        p,r=step(p,qnorm,k)
        lam=true
        L=nextL
        soft=max(nextSoft,F(9,10)*key)
        conditional=max(nextConditional,key)
        if k==0 and u[k]:
            conditional=max(conditional,key/u[k]);soft=max(soft,F(9,10)*key/u[k])
        assert conditional<=lam and soft<=lam
    counts['fallback']+=1
    assert not any(p[:w])
def run(n,w):
    counts=Counter()
    for q in product(*[range(1 if j<w else 0,3) for j in range(n)]):
        for e in product(range(3),repeat=n):
            if not sum(e):continue
            marginal(norm(e),norm(q),w);counts['marginals']+=1
            for u in product([F(0),F(1,2),F(3,4)],repeat=w):
                counts['paths']+=1;verify(q,e,u,counts)
    return counts
fields='marginals paths tested accepted nonfirst fallback tie candidate_zero unobserved_zero_q plain_reject cond_reject'.split()
out=csv.writer(sys.stdout,lineterminator='\n');out.writerow(['N','width',*fields])
for n,w in [(3,2),(4,3)]:
    data=run(n,w);out.writerow([n,w,*[data[k] for k in fields]]);sys.stdout.flush()
