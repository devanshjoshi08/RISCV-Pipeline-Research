"""Exact feasible-index calculation versus unconstrained nonnegative hidden weights."""
from pathlib import Path
import sys,random,hashlib,itertools as it
from collections import Counter
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scratch/congruence/lib'))
import z3 as Z
O=F(0)
def face(q,e,U,W,i,z):
    # Pick an affine supporting line of the candidate's threshold at z.
    a,b=O,O
    for j in range(i+1):
        Q=sum(q[j:])+W
        live=a*z+b
        mass=sum(v for v,x in zip(q[j:],e[j:]) if v*live>=x)
        fixed=sum(x for v,x in zip(q[j:],e[j:]) if v*live<x)
        use=(W*live<z)
        if not use:mass+=W
        c=(a*mass+int(use))/Q;d=(b*mass+fixed)/Q
        if j==i:return a+(c-a)*U[i],b+(d-b)*U[i]
        a,b=c,d
def threshold(q,e,U,W,i,metrics):
    r=e[i]/q[i]
    if r==0:return O
    if i==0 and U[0]==0:return None
    # f_k(z)≥z/Q_{k-1}. For first d use u0*z/Q0.
    z=r*(sum(q)+W)/(U[0]if i==0 else 1)
    for n in range(1000):
        a,b=face(q,e,U,W,i,z)
        assert a*z+b>=r
        metrics['faces']+=1;metrics['max_steps']=max(metrics['max_steps'],n+1)
        if b>=r:return O
        assert a>0
        t=(r-b)/a
        if t==z:return t
        assert 0<=t<z
        z=t
    raise ArithmeticError
def scalar(q,e,U,hidden,metrics):
    z=O;W=sum(hidden);out=[]
    for i in range(len(U)):
        if z is None:out.append(False);continue
        a,b=face(q,e,U,W,i,z)
        accept=a*z+b<e[i]/q[i];out.append(accept)
        if accept and i+1<len(U):
            z=threshold(q,e,U,W,i,metrics)if hidden else None
            assert z is None or z>0
    return out
def unrestricted(q,e,U,hidden):
    # No shared lambda and no lumping. Solve for any hidden masses in unnormalized
    # successive target updates. Each live candidate probability is p_i / sum(p).
    def val(x):return Z.RealVal(str(x))
    p=[val(x)for x in e]+[Z.Real('x%d'%i)for i in range(len(hidden))]
    q=q+hidden
    solver=Z.SolverFor('QF_LRA')
    solver.add([v>=0 for v in p[len(e):]])
    ans=[]
    for i,u in enumerate(U):
        s=Z.Real('m%d'%i);solver.add(s==sum(p),s>0)
        Q=sum(q[i:]);cut=val(u*q[i]/Q)*s
        test=solver.check(p[0]>cut)
        assert test==Z.sat or test==Z.unsat
        ans.append(test==Z.sat)
        solver.add(p[0]<=cut)
        t=[]
        for j,v in enumerate(p[1:]):
            y=Z.Real('w_%d_%d'%(i,j))
            x=v-val(q[i+1+j]/Q)*s
            solver.add(y==Z.If(x>0,x,val(O)))
            t.append(y)
        p=t
    return ans
def cases():
    # Complete tiny grid, including conditions where the first probability is zero.
    for q in it.product([1,3],repeat=2):
        for e in it.product([0,1,3],repeat=2):
            for u in it.product([O,F(1,2),F(3,4)],repeat=2):
                for h in [(),(0,0),(1,2),(0,3)]:yield q,e,u,h
    rng=random.Random(4171203)
    for _ in range(650):
        n=rng.randrange(3,7);m=rng.randrange(4);v=rng.randrange(6)
        qr=[rng.choice((1,1,2,4,8,29))for i in range(n)]
        qr+=[rng.randrange(0,9)for i in range(m)]
        er=[rng.randrange(0,11)for i in qr]
        u=[F(rng.randrange(0,9),9)for i in range(n)]
        h=[rng.choice([0,0,1,4,22])for i in range(v)]
        yield qr,er,u,h
if __name__=='__main__':
    c=Counter();digest=hashlib.sha256()
    for case in cases():
        q,e,u,h=[list(map(F,v))for v in case]
        answer=unrestricted(q,e,u,h)
        test=scalar(q,e,u,h,c)
        assert answer==test,(q,e,u,h,answer,test)
        digest.update(bytes(answer));c['cases']+=1;c['queries']+=len(answer);c['feasible']+=sum(answer)
        c['nonprefix']+=any(a and not b for a,b in zip(answer[1:],answer))
        c['degenerate_known']+=sum(e)==0;c['empty']+=not h;c['Wzero']+=bool(h)and not sum(h)
        c['multi_hidden']+=sum(x>0 for x in h)>1
    print('measure,value')
    for k in sorted(c):print(k,c[k],sep=',')
    print('feasible_bits_sha256',digest.hexdigest(),sep=',')
