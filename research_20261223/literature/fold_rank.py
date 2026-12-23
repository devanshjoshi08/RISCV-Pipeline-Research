"""Bit lower bounds for exact recovery of all geometric folded histories.

Explicit GF(2) row rank and independent finite local proof. Assumes arbitrary
5-bit incoming symbols and no restrictions on prior raw history.
"""
from itertools import chain, pairwise
from functools import lru_cache
import csv,sys
N=(3,5,7,9,11,13,16,19,22,26,31,36,43,50,60,70,83,98,116,136,161,190,225,265,369,515,718,1000)
W=(23,13,14)
B=5
def rank(rows):
    basis={}
    for v in rows:
        while v:
            i=v.bit_length()
            if i not in basis:
                basis[i]=v
                break
            v^=basis[i]
    return len(basis)
def column(pos):
    a=0
    for w in W:a=(a<<w)|(1<<(pos%w))
    return a
def formula(k):
    d=B*(k-1)
    return d+sum(min(d+48,B*(n-m)) for m,n in pairwise((0,)+N))
def lemma():
    # 2 equalities among three total parities, and 48 independent consecutive columns.
    assert sum(W)-len(W)+1==48
    assert rank(column(i) for i in range(48))==48
    # Any other contiguous start is a rotation in each width.
    # Jointly recover both 5-bit symbols from each incremental difference.
    for n in N:
        assert rank(column(off+i) for off in (0,B*n) for i in range(B))==2*B
@lru_cache(None)
def rows(n,w):
    return tuple(sum(1<<p for p in range(bit,B*n,w)) for bit in range(w))
def folds(at,ids=N):
    return (r<<(B*at) for n in ids for w in W for r in rows(n,w))
def columns(at,ids=N):
    """Tag/index effects given PC and phist from elsewhere. Correct 2025 NG widths."""
    for n in ids:
        ix,t,u=[rows(n,w) for w in W]
        # (1+x)(1+x+x^2) applied in right shifts by 10 to a 23-bit fold, low ten survive.
        yield from (r<<(B*at) for r in ix[:10])
        alt=[0]+list(u)
        tmp=[a^b for a,b in zip((*t,0,0),alt)]
        mid=[a^(tmp[i+14] if i+14<len(tmp) else 0) for i,a in enumerate(tmp)]
        yield from ((mid[i]^(mid[i+12] if i+12<len(mid) else 0))<<(B*at) for i in range(14))
def positions(ages):
    return (1<<p for a in ages for p in range(a*B,(a+1)*B))
def block(k,first=0):
    return (r for t in range(first,first+k) for r in folds(t))
def costs(k,first,label,side):
    side=list(side)
    given=rank(side)
    need=rank(chain(side,block(k,first)))-given
    return k,first,label,len(side),given,need,formula(k)-need
def run():
    lemma()
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(('snapshots','newest_age','available','raw_side_bits','side_rank','needed','reduction'))
    for k in (1,2,4,8,9,16,32,64,128):
        actual=rank(block(k))
        assert actual==formula(k),(k,actual,formula(k))
        out.writerow(costs(k,0,'none',[]))
    k=8
    for t in (0,8,24,56,120):
        out.writerow(costs(k,t,'live',folds(0)))
        for n in (32,64,128,256):
            out.writerow(costs(k,t,'raw'+str(n),positions(range(n))))
        out.writerow(costs(k,t,'live_and_raw128',chain(folds(0),positions(range(128)))))
    for n in (0,43,83,98,116,136,161,190,225):
        out.writerow(costs(k,0,'aligned_'+str(n),positions(range(k-1+n))))
    for which,n in [('min',N[:1]),('max',N[-1:]),('max2',N[-2:]),('all',N)]:
        out.writerow(costs(k,0,'lookups_'+which,chain.from_iterable(columns(t,n) for t in range(k))))
        out.writerow(costs(k,0,'lookups_in_'+which,chain(positions(range(k-1)),chain.from_iterable(columns(t,n) for t in range(k)))))
    out.writerow(costs(k,0,'lookups_anchor',columns(k-1)))
    out.writerow(costs(k,0,'lookups_anchor_recent98',chain(columns(k-1),positions(range(k-1+98)))))
if __name__=='__main__':run()
