"""Independent finite test of the compulsory-refinement hypothesis.
Reconstruct the search afresh by sorting Python sets, with no C++ transcripts.
Every initially discovered score includes an exact root, unfiltered directed graph.
"""
from itertools import product
from random import Random
from collections import Counter
def run(graph,scores,ef,lb=None):
    discovered={0}
    expanded=set()
    known={0}
    record=[]
    while True:
        key=lambda j:(scores[j],j)
        visible=sorted(discovered if lb is None else known,key=key)
        cutoff=key(visible[ef-1]) if len(visible)>=ef else (float('inf'),0)
        def estimate(j):
            if lb is None or j in known:return key(j)
            return lb[j],j
        left=discovered-expanded
        if not left:break
        v=min(left,key=estimate)
        if estimate(v)>cutoff:break
        if lb is not None and v not in known:
            known.add(v)
            continue
        new=graph[v]-discovered
        record.append((key(v),frozenset(new)))
        expanded.add(v);discovered.update(new)
    return tuple(record),tuple(map(key,visible[:ef])),frozenset(known-{0})
def suffix(tr,final,ef,lb):
    revealed=set()
    maximum=final[-1] if len(final)==ef else (float('inf'),0)
    for d,children in tr[::-1]:
        for v in children:
            if (lb[v],v)<=maximum:revealed.add(v)
        maximum=max(maximum,d)
    return frozenset(revealed)
def case(graph,scores,ef,lb,tab):
    # Knowledge model: independent integers, attainable closed lower endpoints,
    # and scores at least as large as max(scores)+1 are admissible for every id.
    tr,f,_=run(graph,scores,ef)
    lt,g,q=run(graph,scores,ef,lb)
    assert (lt,g)==(tr,f)
    assert suffix(tr,f,ef,lb)==q
    ids=tuple(x[0][1] for x in tr)
    visited=set().union(*(x[1]for x in tr))
    mod=list(scores)
    for v in visited:
        # A one-coordinate witness with all unqueried alternatives arbitrary.
        old=scores[v]
        options=(lb[v],max(scores)+1)
        found,changed_id,changed_top=False,False,False
        for item in options:
            mod[v]=item
            a,b,_=run(graph,mod,ef)
            found|=(tr,f)!=(a,b)
            changed_id|=ids!=tuple(x[0][1]for x in a)
            changed_top|=f[:1]!=b[:1]
        mod[v]=old
        assert (v in q)==found,(graph,scores,ef,lb,tr,f,q,v)
        tab['visited']+=1
        tab['mandatory']+=int(found)
        tab['weak_id']+=int(changed_id)
        tab['top1']+=int(changed_top)
        if (v in q) and v not in ids:assert changed_id
    tab['queries']+=1
def full():
    t=Counter();n=3
    variants=list(product(*(tuple({j for j in range(n)if j!=i and (mask>>j)&1} for mask in range(1<<n)if not (mask>>i)&1)for i in range(n))))
    assert len(variants)==64
    options=[(d,low)for d in range(3)for low in range(d+1)]
    for graph in variants:
        for rows in product(options,repeat=n):
            scores,lb=zip(*rows)
            for ef in range(1,n+1):case(graph,scores,ef,lb,t)
    print('every 3-vertex directed graph, every score in [0,2], all legal integer bounds',dict(t))
def sweep():
    r=Random(771433)
    for n in (4,7,15,25):
        t=Counter()
        for i in range(750):
            prob=r.choice((.05,.15,.25,.5,.9))
            graph=[{j for j in range(n)if j!=k and r.random()<prob}for k in range(n)]
            ef=r.randint(1,n)
            scores=[r.randint(0,7)for j in graph]
            lb=[r.randint(0,d)for d in scores]
            case(graph,scores,ef,lb,t)
        print('random vertices',n,dict(t))
if __name__=='__main__':full();sweep()
