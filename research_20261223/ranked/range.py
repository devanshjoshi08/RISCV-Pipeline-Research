"""Single-row exact check of whole-interval conversion, including the inherited prefix rank."""
from itertools import product,accumulate
from collections import defaultdict,Counter
from fractions import Fraction as F
from math import log2,prod
from random import Random

def draw(r,c,m,getbit):
    assert 0<=r<c<=m
    size=0
    while c!=m:
        r=(r<<1)+getbit();c<<=1;size+=1
        if c>=m:
            if r<m:return r,size
            r-=m;c-=m
    return r,size

def expected(c,m):
    # Exact sum of continuation probabilities, grouping the doubling orbit.
    seen={};z=c%m;k=0;a=F()
    while z and z not in seen:
        seen[z]=(k,a)
        a+=F(z,c<<k)
        z=2*z%m
        k+=1
    if z:
        first,prior=seen[z]
        a=prior+(a-prior)/(1-F(1,1<<(k-first)))
    return a

def intervals(q,p):
    # Consecutive surplus intervals matched without materializing any tickets.
    assert sum(q)==sum(p)
    c=[min(u,v)for u,v in zip(q,p)]
    for x,n in enumerate(c):
        if n:yield x,x,0,0,n
    neg=[0,*accumulate(a-d for a,d in zip(q,c))]
    pos=[0,*accumulate(b-d for b,d in zip(p,c))]
    for i in range(len(q)):
        for j in range(len(p)):
            u=max(neg[i],pos[j]);v=min(neg[i+1],pos[j+1])
            if u<v:yield i,j,c[i]+u-neg[i],c[j]+u-pos[j],v-u

def verify(q,p,M,N):
    # Independent source-atom histogram and destination bands. M,N counts
    # valid original prefix ranks and ranks still eligible for acceptance.
    assert M>N>=0
    moves={};bands={};S=M-N
    for x,y,a,b,w in intervals(q,p):
        for k in range(w):
            assert (x,a+k)not in moves
            moves[x,a+k]=(y,b+k)
        l=max(0,b*M-N*p[y]);h=(b+w)*M-N*p[y]
        if h>l:bands[x,y]=(l,h)
    assert len(moves)==len(set(moves.values()))==sum(q)
    labels=defaultdict(list);arr=Counter();emit=Counter()
    for x,n in enumerate(q):
        for h in range(min(M*n,N*p[x]),M*n):
            u,r=divmod(h,M)
            y,v=moves[x,u];arr[x]+=1
            D=v*M+r-N*p[y]
            if D<0:
                assert x!=y;emit[y]+=1
            else:
                assert 0<=D<S*p[y]
                labels[x,y].append(D)
    assert set(labels)==set(bands)
    for i in range(len(p)):
        assert arr[i]==max(0,M*q[i]-N*p[i])
        assert emit[i]==max(0,N*p[i]-M*q[i])
    cost=lower=reset=0.;coverage=Counter();mass=0
    for (x,y),candidates in labels.items():
        l,h=bands[x,y];w=h-l;k=S*p[y]
        assert sorted(candidates)==list(range(l,h))
        assert 0<w<=k
        mass+=w
        cost+=w*float(expected(w,k))
        reset+=w*float(expected(1,p[y]))
        lower+=w*log2(k/w)
        # Each residue/rank pair occurs with probability 1/k given x,y.
        coverage[y]+=F(w,k)
    assert mass==S*sum(p)
    assert all(coverage[y]==int(p[y]>0)for y in range(len(p)))
    return [cost/mass,lower/mass,reset/mass]

def test_bits():
    checks=0
    for m in range(1,99):
        for c in range(1,m+1):
            bits=float(expected(c,m));info=log2(m/c)
            assert info-1e-12<=bits<=info+2+1e-12
            # Every exit level emits an equal number of tickets of each class.
            width=c
            for t in range(15):
                if width>=m:width-=m
                if width==0:break
                width*=2
                assert width<2*m
            checks+=1
    rng=Random(8237329);trials=50000
    for m,c in [(73,15),(81,40),(99,98),(5,1)]:
        out=Counter();cost=0
        for _ in range(trials):
            r,bits=draw(rng.randrange(c),c,m,lambda:rng.getrandbits(1))
            assert 0<=r<m
            out[r]+=1;cost+=bits
        print('fdr',c,m,'mean measured and exact',cost/trials,float(expected(c,m)),'chi2',sum((out[i]-trials/m)**2/(trials/m)for i in range(m)))
    return checks

def run():
    print('size pairs',test_bits())
    cases=0
    agg=defaultdict(lambda:[0,0.,0.,0.])
    for T in [2,3,4,5,7]:
        laws=[(a,b,T-a-b)for a in range(T+1)for b in range(T+1-a)]
        for q,p in product(laws,repeat=2):
            for M in range(1,7):
                for N in range(M):
                    cost,entropy,reset=verify(q,p,M,N)
                    r=agg[T];r[0]+=1
                    for j,x in enumerate([cost,entropy,reset]):r[j+1]+=x
                    cases+=1
    for t,(n,*x) in agg.items():print('ternary',t,n,'mean fresh bits, info, full rank reset',*[round(v/n,6)for v in x])
    print('cases',cases)
if __name__=='__main__':run()
