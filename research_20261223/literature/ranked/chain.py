"""Exact integer enumeration of stale proposals after the first changed vector.

Different construction from the receiver kernel. Build permutations by matching
finite ticket tables, then force matches by swapping images one rank at a time.
Every new slot draws fresh root tickets. Observation histograms concern FULL
output prefixes, not only independent token frequencies.
"""
from collections import Counter
from functools import cache
from itertools import product
from math import prod
from random import Random
from fractions import Fraction
import csv
import sys


@cache
def size(q):
    return {x:prod(a[i] for a,i in zip(q,x))
            for x in product(*(range(len(a)) for a in q))}


@cache
def pool(q):
    return tuple((x,r) for x,n in size(q).items() for r in range(n))


@cache
def label_pairs(q,p,grouped):
    """Map each pair of subtickets to a parent ticket by sorting."""
    n=len(q)//2
    a,b=q[:n],q[n:]
    l,r=p[:n],p[n:]
    def key(t):
        (x,i),(y,j)=t
        # An index exceeding the opposite-side mass is a surplus.
        # For ordinary independent refresh use lexicographic Cartesian order.
        return (x+y,grouped and j>=size(r)[y],grouped and i>=size(l)[x],i,j)
    return dict(zip(sorted(product(pool(a),pool(b)),key=key),pool(q)))


@cache
def perm(q,p,salt,grouped=True):
    assert len(salt)==len(q)==len(p)
    src,dst=pool(q),pool(p)
    same=set(src)&set(dst)
    assert len(src)==len(dst)==prod(map(sum,p))
    if len(q)==1:
        x=sorted(set(src)-same)
        y=sorted(set(dst)-same)
        k=salt[0]%len(x) if x else 0
        return {**{t:t for t in same},**dict(zip(x,y[k:]+y[:k]))}
    n=len(q)//2
    left=perm(q[:n],p[:n],salt[:n],grouped)
    right=perm(q[n:],p[n:],salt[n:],grouped)
    target=label_pairs(p,q,grouped)
    f={k:target[left[a],right[b]] for (a,b),k in label_pairs(q,p,grouped).items()}
    if not grouped:
        return f
    # One-unit Sharpe exchange at each nonfixed common ticket. Does not
    # simulate a sampled path or assume a bound on the number of transitions.
    restore={b:a for a,b in f.items()}
    old=f.copy()
    for t in sorted(same):
        if f[t]!=t:
            outgoing,incoming=f[t],restore[t]
            f[t],f[incoming]=t,outgoing
            restore[t],restore[outgoing]=t,incoming
    assert set(f.values())==set(dst)
    assert all((k in same)==(k==v)==(k[0]==v[0]) for k,v in f.items())
    assert all(k in same or f[k] in [old[k],old.get(old[k])] for k in f)
    for sl in (slice(0,n),slice(n,None)):
        pairs=lambda a:Counter((x[sl],y[sl]) for (x,_),(y,_) in a.items())
        assert pairs(old)==pairs(f)
    return f


@cache
def ticks(q,p,salt):
    """Count visits in the native traversal via the independent tables."""
    f=perm(q,p,salt)
    if len(q)==1:return {a:1 for a in f}
    n=len(q)//2
    left=perm(q[:n],p[:n],salt[:n])
    right=perm(q[n:],p[n:],salt[n:])
    lc=ticks(q[:n],p[:n],salt[:n])
    rc=ticks(q[n:],p[n:],salt[n:])
    keys=label_pairs(q,p,True)
    dest=label_pairs(p,q,True)
    split={v:2+lc[a]+rc[b] for (a,b),v in keys.items()}
    old={v:dest[left[a],right[b]] for (a,b),v in keys.items()}
    return {k:1 if k==v else 1+split[k]+(split[old[k]] if v!=old[k] else 0)
            for k,v in f.items()}


def binary(z,t):
    return tuple((i,t-i) for i in z)


class Fixture:
    def __init__(self,seed,t,h,n,interior):
        self.h,self.n,self.k=h,n,t**h
        self.q=binary(tuple(1+(i%(t-1)) for i in range(h)),t)
        self.alphabet=tuple(size(self.q))
        rng=Random(seed)
        self.p={prefix:binary([rng.randrange(int(interior),t+1-int(interior))
                               for _ in range(h)],t)
                for i in range(n) for prefix in product(self.alphabet,repeat=i)}
        self.oracle=Counter({():1})
        for _ in range(n):
            self.oracle=Counter({a+(x,):v*w for a,v in self.oracle.items()
                                 for x,w in size(self.p[a]).items() if w})
        assert sum(self.oracle.values())==self.k**self.n


def simulate(model,mode,W=4):
    n,h,K=model.n,model.h,model.k
    # Use an integer denominator big enough even when scheduled width shrinks,
    # then grows, with all discarded suffixes redrawn independently on entry.
    scale=K**(n*W)
    active=Counter({((),(),model.q,False):scale})
    final=Counter()
    histogram=Counter()
    waves=draws=retained=shrunk=0
    for wave in range(n):
        new=Counter()
        for (prefix,cache_,prior,slow),mass in active.items():
            width=W
            if mode.startswith('adaptive') and wave%2:
                width=1+sum((j+1)*(sum(v)+1) for j,v in enumerate(prefix))%2
            if slow:width=1
            length=min(width,n-len(prefix))
            if len(cache_)>length:
                shrunk+=mass
            cache_=cache_[:length]
            refill=length-len(cache_)
            draws+=mass*refill
            waves+=mass
            unit,rem=divmod(mass,K**refill)
            assert rem==0
            for fresh in product(pool(prior),repeat=refill):
                queue=cache_+tuple((prior,u) for u in fresh)
                proposals=tuple(u[0] for q,u in queue)
                # Every speculative row was evaluated under the ORIGINAL
                # proposals. Later corrected outputs never enter this wave.
                pmfs=tuple(model.p[prefix+proposals[:j]] for j in range(length))
                out=prefix
                tail=[]
                closed=False
                drop=False
                maxcost=0
                for j,((q,u),p) in enumerate(zip(queue,pmfs)):
                    salt=tuple((wave+3)*(j+1)*(k+2)+k for k in range(h))
                    if mode in ('time_all','time_redraw') or (mode=='time_used' and not closed):
                        maxcost=max(maxcost,ticks(q,p,salt)[u])
                    if not closed:
                        assert p==model.p[out]
                        histogram[wave,j,out,q,u]+=unit
                        grouped=mode!='independent'
                        if mode=='adaptive_mode':
                            grouped=bool((wave+j+sum(map(sum,out)))%2)
                        v=perm(q,p,salt,grouped)[u]
                        if mode=='self_choice' and u[0][0]:
                            v=perm(q,p,salt,False)[u]
                        out+=v[0],
                        if u[0]!=v[0]:closed=True
                    elif mode not in ('fresh','time_redraw') and not drop:
                        r=perm(q,p,salt,mode=='joint_tail' or
                               (mode=='adaptive_mode' and bool(sum(map(sum,out))%2)))[u]
                        if mode=='zero':
                            r=r[0],0
                        if mode=='adaptive_peek' and not tail and r[0]!=u[0]:
                            drop=True
                            continue
                        if mode=='adaptive_slow' and not tail and perm(q,p,salt)[u][0]!=u[0]:
                            drop=True
                            continue
                        if mode=='adaptive_choose' and r[0]!=u[0]:
                            r=perm(q,p,salt,True)[u]
                        tail.append((p,r))
                retained+=unit*len(tail)
                if len(out)==n:
                    final[out]+=unit
                else:
                    new[out,tuple(tail),pmfs[-1],maxcost>5]+=unit
        active=new
    assert not active and sum(final.values())==scale
    tv=Fraction(sum(abs(final[a]-model.oracle[a]*(scale//K**n))
                    for a in set(final)|set(model.oracle)),2*scale)
    bins=Counter()
    for key,v in histogram.items():
        bins[key[:-1]]+=v
    uneven=sum(any(K*histogram[group+(u,)]!=v for u in pool(group[-1]))
               for group,v in bins.items())
    return tv,uneven,len(bins),*(str(Fraction(v,scale)) for v in (waves,draws,retained,shrunk))


def main():
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('seed,T,H,N,interior,mode,TV,uneven,strata,mean_waves,mean_draws,mean_kept,mean_shrinks'.split(','))
    for args in [(19,3,2,4,True),(31,3,2,4,False),(11,2,3,4,False),(72,2,2,6,False)]:
        m=Fixture(*args)
        for mode in ['joint','independent','fresh','joint_tail','adaptive','adaptive_mode',
                     'time_used','time_all','time_redraw','zero','adaptive_peek','adaptive_slow',
                     'adaptive_choose','self_choice']:
            r=simulate(m,mode)
            if mode in ['joint','independent','fresh','joint_tail','adaptive','adaptive_mode','time_used','time_redraw']:
                assert r[0]==r[1]==0
            out.writerow([*args,mode,*r])
            sys.stdout.flush()


if __name__=='__main__':
    main()
