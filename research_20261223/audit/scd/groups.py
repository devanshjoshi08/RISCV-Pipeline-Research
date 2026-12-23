"""Three symbols of an active width>=4 window. Pure finite probability algebra.
U,V each have m active labels. J-2m further labels are initially possible.
Never import the upstream implementation or model."""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import csv,sys
def bias(m,J,e,verbose=False):
    assert J>=2*m and m>=1
    a=F(1,J)
    p1=[1-e,e]
    second=[e,1-e]
    third=[F(1,4),F(3,4)]
    counts=[m,J-m]
    pieces=[];equal=0;redraw=0
    for x,y in product(range(2),repeat=2):
        w=p1[y]*(counts[x]-(x==y))/J
        u,v=second[x],second[y]
        reject=(1-a)*abs(u-v)+a*(1-(u*v+(1-u)*(1-v))/m)
        q,p=third[x],third[y]
        point=p*(1-p)*(1-2*q)/m
        wide= -p*(q-p)/q if q>p else (1-p)*(p-q)/(1-q)
        term=w*reject*(a*point+(1-a)*wide)
        pieces.append(term)
        if verbose:print(x,y,'weight',w,'reject2',reject,'d_point',point,'d_wide',wide,'term',term)
    delta=sum(pieces)
    direct=sum(yi*pi for yi,pi in zip(p1,third))
    return direct+delta,direct,delta

# Independent brute force integrates a symbolic verifier over every label.
# A proposal is a pair (symbol, vector). Keep the old vector on match
# in the method under test; the control always stores the target vector.
def enumerate_small(m,J,e,update):
    def prob(u):
        return tuple([u/m]*m+[(1-u)/m]*m+[F(0)]*(J-2*m))
    def row(h):
        return prob(([1-e],[e,1-e],[F(1,4),F(3,4)])[len(h)][int(len(h)>0 and h[0]>=m)])
    def one(d,p):
        x,q=d
        n=min(q[x],p[x])/q[x]
        if n:yield (x,p if update else q),True,n
        if n<1:
            r=[max(pi-qi,0)for pi,qi in zip(p,q)]
            for y,b in enumerate(r):
                if b:yield (y,p),False,(1-n)*b/sum(r)
    kernel=defaultdict(F)
    for choice in product(range(J),repeat=3):
        draft=tuple((x,tuple(F(j==x)for j in range(J)))for x in choice)
        kernel[(),draft]=F(1,J**3)
    out=defaultdict(F)
    while kernel:
        nxt=defaultdict(F)
        for (committed,draft),wt in kernel.items():
            labels=tuple(x for x,v in draft)
            for path in product(*(one(d,row(committed+labels[:i]))for i,d in enumerate(draft))):
                w=wt
                for z in path:w*=z[2]
                edge=next((j+1 for j,z in enumerate(path) if not z[1]),len(path))
                new=committed+tuple(z[0][0]for z in path[:edge])
                if len(new)==3:out[new]+=w
                else:nxt[new,tuple(z[0]for z in path[edge:])]+=w
        kernel=nxt
    assert sum(out.values())==1
    target={h:row(())[h[0]]*row(h[:1])[h[1]]*row(h[:2])[h[2]]for h in product(range(J),repeat=3)}
    assert sum(target.values())==1
    tv=sum(abs(out[h]-p)for h,p in target.items())/2
    if update:assert not tv
    z=sum(w for h,w in out.items()if h[-1]<m)
    z0=sum(w for h,w in target.items()if h[-1]<m)
    return z,z0,tv
if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['m','J','e','carry_U','direct_U','bias','absolute','brute_JointTV','fixed_TV'])
    for m,J in [(1,2),(1,3),(2,4),(2,5),(3,7),(1000,8192)]:
        for eps in [F(1,8),F(1,4),F(1,2)]:
            est,ref,delta=bias(m,J,eps)
            if m<10:
                z,z0,tv=enumerate_small(m,J,eps,False)
                fix=enumerate_small(m,J,eps,True)
                assert (est,ref)==(z,z0) and z0==fix[0],(m,J,eps,z,z0,tv,est,ref,fix)
            out.writerow([m,J,eps,est,ref,delta,abs(float(delta)),tv if m<10 else '',fix[2]if m<10 else ''])
