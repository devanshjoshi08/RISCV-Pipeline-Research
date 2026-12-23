"""Non-RTL prefix ring differential, exactly six systematic helper bits."""
from algebra import matrix, apply, L,W,footprint
from itertools import combinations
from random import Random
from collections import Counter
from functools import lru_cache
import sys,csv
K=8;B=5;Q=128;U=40
RAW,NEED,MIN=footprint(L,K,Q)
NEED.add(-1)
MASK=0x9e01000000
assert MASK.bit_count()==6 and MIN==142
OUT=[matrix(n*B,W) for n in L]
H=matrix(U,W)
def bitfold(r,lines):
    return sum(((r&m).bit_count()&1)<<i for i,m in enumerate(lines))
def rot(p,d):
    out=0;i=0
    for w in W:
        s=d%w;mask=(1<<w)-1
        v=(p>>i)&mask
        out|=(((v<<s)|(v>>(w-s)))&mask)<<i
        i+=w
    return out
def inverse():
    # Enumerate all ways to use at most eight physical bits, two per
    # H equation and one per stored raw helper. No solver dependency.
    opts={1<<i:(1,0,1<<i) for i in range(U) if (MASK>>i)&1}
    for n in range(1,5):
        for z in combinations(range(50),n):
            p=sum(1<<a for a in z);v=apply(H,p);unknown=v&~MASK;known=v&MASK
            if unknown.bit_count()!=1:continue
            score=2*n+known.bit_count()
            if score<=8:opts[unknown]=min(opts.get(unknown,(9,)),(score,p,known))
    assert len(opts)==U
    inv=[opts[1<<i] for i in range(U)]
    assert all((apply(H,p)^m)==1<<i for i,(_,p,m) in enumerate(inv))
    return inv
INV=inverse()
def decode(p,q,side):
    delta=q^rot(p,U)
    return sum((((r&delta).bit_count()+(s&side).bit_count())&1)<<j for j,(_,r,s)in enumerate(INV))
def advance(p,raw,n):return rot(p,B*n)^bitfold(raw,H)
class Ring:
    def __init__(self,size,banks):
        self.size=size
        self.buf=[(0,0)]*size
        self.ids=list(range(-size,0));self.ids[0]=0
        self.t=0;self.live=0;self.used=set();self.nwrite=0;self.uses=Counter()
        assert self.size>=MIN and self.size%banks==0
        assert len({s%banks for s in NEED})==len(NEED)
    def get(self,g):
        self.used.add(g)
        assert self.ids[g%self.size]==g,(g,self.t)
        return self.buf[g%self.size]
    def write(self,x):
        assert 0<=x<32
        self.live=(self.live<<5)|x
        self.t+=1
        if self.t%K==0:
            g=self.t//K
            a=advance(self.get(g-1)[0],self.live,K)
            self.buf[g%self.size]=a,self.live&MASK
            self.ids[g%self.size]=g;self.live=0
            self.nwrite+=1
    def word(self,g):
        if g==self.t//K:
            self.uses['live']+=1
            return self.live<<((K-self.t%K)*B)
        p=self.get(g)[0];q,c=self.get(g+1)
        return decode(p,q,c)
    def prefix(self,t):
        g,d=divmod(t,K);p=self.get(g)[0]
        return advance(p,self.word(g)>>((K-d)*B),d) if d else p
    def squash(self,t):
        assert self.t-Q<=t<self.t
        g,d=divmod(t,K)
        # All holes remain stale by design. Only the target prefix survives.
        self.live=self.word(g)>>((K-d)*B)
        self.t=t
    def check(self,t,raw):
        assert self.t-Q<=t<=self.t
        self.used.clear()
        p=self.prefix(t)
        for i,n in enumerate(L):
            state=p^rot(self.prefix(t-n),B*n)
            assert state==bitfold(raw,OUT[i]),(n,t,self.t)
            g,d=divmod(t-n,K)
            expiring=(self.word(g)>>((K-1-d)*5))&31
            assert expiring==(raw>>(5*(n-1)))&31
        offsets={t//K-z for z in self.used}
        assert not(offsets-NEED)
        self.uses['queries']+=1
        self.uses['max_access']=max(self.uses['max_access'],len(offsets))
def run(seed,steps):
    random=Random(seed);raw=[0]
    systems=[Ring(142,142),Ring(188,94)]
    now=0;floor=0;count=Counter();mask=(1<<(1000*5))-1
    for i in range(steps):
        if now>floor and (i%1021==0 or random.random()<.004):
            delta=now-floor if i%1021==0 else random.randint(1,now-floor)
            now-=delta
            count['squash']+=1
            count['full']+=int(delta==Q)
            for r in systems:r.squash(now)
            del raw[now+1:]
        x=random.randrange(32)
        for r in systems:r.write(x)
        raw.append(((raw[-1]<<5)|x)&mask);now+=1
        floor=max(floor,now-Q)
        if i%53==0 or i<72:
            for t in {now,floor,random.randint(floor,now)}:
                for r in systems:r.check(t,raw[t])
    for r in systems:
        print(seed,steps,r.size,now,r.nwrite,count['squash'],count['full'],r.uses['queries'],r.uses['max_access'],r.uses['queries']*len(L)*3)
if __name__=='__main__':
    print('seed steps rows final completed_words squashes full_squashes queries max_unique_reads fold_checks')
    for n in [371,1911]:run(n,40000)
