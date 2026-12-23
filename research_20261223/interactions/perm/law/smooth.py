"""Continuous weight interpolation with a binomial-envelope certificate, K=1."""
import numpy as np
from scipy.optimize import linprog
from scipy.stats import hypergeom
from functools import lru_cache
from math import comb
from fractions import Fraction as F
@lru_cache(None)
def hyp(m,r):
    return hypergeom.pmf(np.arange(r+1)[None,:],m,np.arange(m+1)[:,None],r)
def objective(w,r,a):
    """The coefficient of each response at each observed-high count, exact expectation over iid latent high bits."""
    n,m=w.shape
    q=np.maximum(0,(w-a)/(1-a))
    p=np.zeros((n,m+1));p[:,0]=1
    for i in range(m):
        b=p[:,:i+1]*q[:,i:i+1]
        p[:,:i+1]-=b
        p[:,1:i+2]+=b
    assert np.max(np.abs(p.sum(-1)-1))<1e-10
    # Conditional on high count k, all lows would have weight a except
    # genuinely small rows with a fixed total deficit independent of k.
    deficit=np.maximum(0,a-w).sum(1,keepdims=True)
    low=a-deficit/np.maximum(1,m-np.arange(m+1))
    L=(p*low)@hyp(m,r)[:,:r]
    H=p@hyp(m,r)[:,1:]
    return np.c_[L*np.arange(r,0,-1),H*np.arange(1,r+1)]
def matrices(m,r,a,D):
    d=np.arange(r+1);S=np.eye(r+1)
    take=(r-d)[:,None]*S[:,:r]
    high=d[:,None]*S[:,1:]
    def den(v):return hyp(D,r)@((v+(m-1)*a)*take+(v+m-1)*high)/m
    A=den(a);B=den(1)
    z=np.zeros_like(A)
    C=np.block([[a*take,high],[A,z],[z,B],[a*B/(1+a),A/(1+a)]])
    q=np.eye(r);dec=q[1:]-q[:-1];conv=dec[:-1]-dec[1:]
    return C,np.kron(np.eye(2),np.r_[dec,conv])
def fit(m,r,a,D,y):
    C,F0=matrices(m,r,a,D)
    lp=linprog(-y,A_ub=np.r_[C,F0],b_ub=np.r_[np.ones(len(C)),np.zeros(len(F0))],bounds=(0,None),method='highs',options={'threads':1,'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not lp.success:raise ValueError(lp.message)
    ints=np.rint(lp.x*1e10).astype(np.int64).reshape(2,r)
    for A in ints:
        for i in range(r-2,-1,-1):
            A[i]=max(0,A[i],A[i+1],2*A[i+1]-A[i+2] if i+2<r else 0)
    x=ints.flatten().astype(float)
    den=int(np.ceil(np.max(C@x)))+1024
    return x/den,ints,den
def certify(m,r,a,D,ints,den):
    """Check exact arithmetic feasibility of a decimal-rational parameterized policy."""
    a=F(str(a));lo,hi=[[F(int(t),den)for t in row]for row in ints]
    for f in lo,hi:
        assert min(f)>=0
        assert all(f[i]>=f[i+1]for i in range(r-1))
        assert all(f[i]-2*f[i+1]+f[i+2]>=0 for i in range(r-2))
    assert all((r-s)*a*(lo[s] if s<r else 0)+s*(hi[s-1] if s else 0)<=1 for s in range(r+1))
    def B(v,f):
        return [((r-s)*(v+(m-1)*a)*(f[s] if s<r else 0)+s*(v+m-1)*(f[s-1] if s else 0))/m for s in range(r+1)]
    L=B(a,lo);H=B(1,hi)
    C=[(a*x+y)/(1+a) for x,y in zip(B(1,lo),B(a,hi))]
    for row in L,H,C:
        for k in range(D+1):
            assert sum(comb(k,j)*comb(D-k,r-j)*x for j,x in enumerate(row))<=comb(D,r)
def panel():
    data=np.load('real.npz')
    print('m R Tpos chosen_a E_fit E_test model_fit model_test min_case max_case',flush=True)
    import csv,json
    baseline={(int(t['m']),int(t['R']),float(t['Tpos'])):t for t in csv.DictReader(open('onreal.txt'),delimiter=' ')}
    with open('trained.jsonl','w') as file:
        for m in (32,64,96,127):
            base=np.vstack([data[f'case{i}_{m}'] for i in range(6)])
            n=len(base)//2
            for r in (8,16):
                for t in (.5,1.,2.):
                    b=baseline[m,r,t];w=base**(1/t);D=128
                    best=-1.
                    for a in (0.0001,1/1024,1/256,1/128,1/64,1/32,.04,1/16,1/8,1/4,.4,.6,.8):
                        y=objective(w,r,a)
                        x,ints,den=fit(m,r,a,D,y[:n].mean(axis=0))
                        score=y@x
                        if score[:n].mean()>best:
                            best=score[:n].mean();choice=(a,score,ints,den)
                    a,s,ints,den=choice
                    certify(m,r,a,D,ints,den)
                    assert s.max()<=1.
                    print(m,r,t,a,b['exp_fit'],b['exp_test'],*['%.6f'%z for z in(best,s[n:].mean(),s[n:].min(),s[n:].max())],flush=True)
                    print(json.dumps([m,r,t,a,D,ints.tolist(),den]),file=file,flush=True)
if __name__=='__main__':panel()
