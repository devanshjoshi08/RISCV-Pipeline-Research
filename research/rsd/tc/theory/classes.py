#!/usr/bin/env python3
"""Independent decoder-level tests. Strings are newest first, always."""
from collections import Counter
from functools import lru_cache
from itertools import product, combinations


def bits(n):
    return (''.join(w) for w in product('01', repeat=n))


def repeated(b, n):
    return (b*((n+len(b)-1)//len(b)))[:n]


@lru_cache(None)
def phases(p, n):
    return {repeated(b, n) for b in bits(p)}


def union(ps, n):
    return set().union(*(phases(p, n) for p in ps))


def length(x, p):
    return next((i for i in range(p, len(x)) if x[i] != x[i-p]), len(x))


def trie_test():
    groups = windows = conflicts = 0
    for w in range(2, 8):
        m = w - 1
        for size in range(1, w):
            for ps in combinations(range(1, w), size):
                caps = {p:w+(p % 3) for p in ps}
                horizon = max(caps.values())
                internal = sum(len(union([p for p in ps if caps[p]>i], i))
                               for i in range(m, horizon))
                for k in range(max(ps), w):
                    groups += 1
                    matches = union(ps, k)
                    if len(matches) < len(union(ps,m)):
                        conflicts += 1
                    # Directly enumerate all windows. Preserve W raw bits whenever
                    # the K-bit prefix does not match any requested period.
                    def label(x):
                        n = m if x[:k] in matches else w
                        return (x[:n],tuple(min(length(x,p),caps[p]) for p in ps))
                    successors = {}
                    for x in bits(horizon):
                        windows += 1
                        out = label(x)
                        edges = tuple(label(y+x[:-1]) for y in '01')
                        assert successors.setdefault(out,edges)==edges
                    raw_extra = ((1 << k)-len(matches)) << (m-k)
                    assert len(successors)==(1 << m)+internal+raw_extra
    print('PASS trie groups=%d divergent=%d windows=%d' % (groups,conflicts,windows))


def finite_test():
    groups = 0
    for w in range(3,8):
        m=w-1
        cap=w+1
        for p in range(1,w):
            for k in range(p,w):
                def label(x):
                    ell=min(cap,length(x,p))
                    return (x[:w if ell<k else m].ljust(w if ell<k else m,'0'),ell)
                cold=set()
                mature=set()
                successors={}
                for n in range(cap+1):
                    for x in bits(n):
                        z=label(x)
                        (cold if n<cap else mature).add(z)
                        edges=tuple(label(y+x) for y in '01')
                        assert successors.setdefault(z,edges)==edges
                assert len(cold-mature)==(1<<p)-1+(m-p)*(1<<(p-1))
                groups+=1
    p,k,w=2,22,30
    extra=(1<<p)-1+(w-1-p)*(1<<(p-1))
    added=(extra+(1<<p)-1)//(1<<p)
    print('PASS finite groups=%d W30/K22/p2 extra=%d finite_cap=%d' %
          (groups,extra, w-1+(1<<(w-1-k))-added))


def refine(output):
    # Equivalence of all future output sequences (Moore minimization).
    def ids(labels):
        assigned={}
        return {x:assigned.setdefault(s,len(assigned)) for x,s in labels.items()}
    classes = ids(output)
    while True:
        updated=ids({x:(c,classes['0'+x[:-1]],classes['1'+x[:-1]])
                     for x,c in classes.items()})
        if updated==classes:
            return len(set(classes.values()))
        classes=updated


def nonuniform_test():
    w,d=5,2
    m=w-1
    blocks=list(bits(d))
    groups=strict=0
    for lut in bits(1<<d):
        rule=dict(zip(blocks,lut))
        edges={q:[y+q[:-1] for y in '01' if rule[y+q[:-1]]==q[-1]] for q in blocks}
        def span(x):
            return next((i for i in range(d,len(x)) if x[i]!=rule[x[i-d:i]]),len(x))
        for cap_tuple in product((w,w+3),repeat=len(blocks)):
            caps=dict(zip(blocks,cap_tuple))
            horizon=max(cap_tuple)
            target={x:(x[:m],min(caps[x[:d]],span(x))) for x in bits(horizon)}
            effective=caps.copy()
            for _ in range(len(blocks)-1):
                effective={q:max([effective[q]]+[effective[r]-1 for r in edges[q]]) for q in blocks}
            online=refine(target)
            static=len(set(target.values()))
            assert static==(1<<m)+sum(c-m for c in caps.values())
            assert online==(1<<m)+sum(c-m for c in effective.values())
            groups+=1
            strict+=int(online>static)
    print('PASS Moore groups=%d online_strictly_larger=%d' % (groups,strict))


def incompatible_test():
    w,k=30,22
    m=w-1
    ps=(11,13)
    roots=union(ps,k)
    templates=union(ps,m)
    counts=Counter(x[:k] for x in templates)
    b=next(x for x in sorted(counts) if counts[x]==2)
    continuations=[repeated(b[:p],m) for p in ps]
    assert all(x[:k]==b for x in continuations)
    assert continuations[0][k]!=continuations[1][k]
    budget=1<<(m-k)
    assert len(union(ps,m+1))==len(templates)
    print('COUNTEREXAMPLE periods=11,13 W=30 K=22 newest_first=%s' % b)
    print('  p11=%s p13=%s' % tuple(continuations))
    print('  roots=%d templates=%d ambiguous=%d deficit_at_C157=%d literal_cap=%d movable_cap=%d' %
          (len(roots),len(templates),sum(t>1 for t in counts.values()),
           budget*(len(templates)-len(roots)),m+budget//max(counts.values()),
           m+budget*len(roots)//len(templates)))
    # Show an actual collision between a long stream and an early mismatch
    # under a naive "choose lowest matching period at K" implementation.
    x=repeated(b[:13],157)
    z=x[:30]+str(1-int(x[30]))+x[31:]
    assert x[:30]==z[:30] and (length(x,13),length(z,13))==(157,30)
    assert x[:30]!=repeated(b[:11],30)
    print('  naive_p11_first same_raw30=%s true_L13=(157,30)' % x[:30])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Python assertions must be enabled')
    trie_test()
    finite_test()
    nonuniform_test()
    incompatible_test()
