"""Exact binary threshold equivalences with a nonempty unconstrained tail."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
import csv,sys

def direct(q,e,u,W):
    # Brute weighted acceptance at the minimum aggregate unseen mass allowing rejection 0.
    # One grouped hidden target is sufficient under the proportional theorem.
    Q=sum(q)+W;S=sum(e)
    first=bool(e[0]*Q>q[0]*u[0]*S)
    if not u[0] and e[0]:return first,False
    z=max(F(0),e[0]*Q/(q[0]*u[0])-S if u[0] else F(0))
    if S+z==0:return False,False
    a=[F(x,S+z) for x in list(e)+[z]]
    b=[F(x,Q) for x in list(q)+[W]]
    assert a[0]<=u[0]*b[0]
    p=[max(F(0),x-y) for x,y in zip(a,b)]
    assert sum(p)>0
    second=p[1]/sum(p)>u[1]*F(q[1],Q-q[0])
    return first,second

def total(q,e,u,W):
    Q=sum(q)+W;S=sum(e)
    first=e[0]*Q>u[0]*q[0]*S
    if not u[0] and e[0]:return first,False
    L=max(F(S,Q),e[0]/(u[0]*q[0]) if u[0]else F(0))
    x=sum(max(F(0),a-L*b)for a,b in zip(e,q))
    y=sum(max(F(0),L*b-a)for a,b in zip(e,q))
    second=e[1]*(Q-q[0])>q[1]*(L*(Q-q[0])+u[1]*max(x,y))
    return first,second

def contrast(q,e,u,W):
    assert len(q)==2
    if not e[0]:return False,e[1]>0
    Q=sum(q)+W;R=Q-q[0]
    x=u[0]*q[0]*e[1]
    return x<(R+q[0]*(1-u[0]))*e[0],x*R>q[1]*(R+u[1]*q[0]*(1-u[0]))*e[0]

def run(extra):
    counts=Counter()
    cases=[(0,0)] if not extra else product(range(3),repeat=2)
    for qe,ee in cases:
        for q0,q1,W,e0,e1 in product(range(1,4),range(1,4),range(4),range(4),range(4)):
            q=[q0,q1]+[qe]*extra;e=[e0,e1]+[ee]*extra
            for u in product([F(0),F(1,3),F(1,2),F(2,3)],repeat=2):
                a=direct(q,e,u,W)
                assert a==total(q,e,u,W),(q,e,u,W,a,total(q,e,u,W))
                if not extra:assert a==contrast(q,e,u,W)
                counts['cases']+=1
                counts['both']+=all(a);counts['neither']+=not any(a)
                counts['first']+=a[0] and not a[1];counts['second']+=a[1] and not a[0]
                counts['zeroHiddenQ']+=not W
                counts['zeroVisibleQ']+=extra and not qe
    return counts
cols='cases both neither first second zeroHiddenQ zeroVisibleQ'.split()
w=csv.writer(sys.stdout,lineterminator='\n');w.writerow(['extra',*cols])
for e in (0,1):
    d=run(e);w.writerow([e,*[d[x]for x in cols]]);sys.stdout.flush()
