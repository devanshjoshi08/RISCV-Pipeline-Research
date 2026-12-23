"""Optimal exchangeable binary profile, fixed first-stage budget, K=1."""
from math import comb
from scipy.optimize import linprog
from scipy.stats import binom,hypergeom
import numpy as np
from closed import exp_mass
from exact import bound,F
def mat(m,r,a):
    k=np.arange(m+1);s=np.arange(r+1)
    H=hypergeom.pmf(s[None,:],m,k[:,None],r)
    lo=(m-k)*a/((m-k)*a+k)
    return H,lo,1-lo
def optimize(H,lo,hi,prior,scale=(1.,1.)):
    # 0<=l_s,h_s ; l_s+h_s<=1. Uniform labels within each observed class.
    n=H.shape[1];z=np.zeros_like(H);eye=np.eye(n)
    A=np.block([[H,z],[z,H],[eye,eye]])
    b=np.concatenate((lo,hi,np.ones(n)))
    q=prior@H
    if q.ndim==2:q0,q1=q
    else:q0,q1=scale[0]*q,scale[1]*q
    p=linprog(-np.r_[q0,q1],A_ub=A,b_ub=b,bounds=(0,1),method='highs',
      options=dict(threads=1,primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9))
    if not p.success:raise ValueError(p.message)
    # Last low and first high are zero by the k=m and k=0 rows.
    l,h=p.x.reshape(2,n)
    assert l[-1]<1e-8 and h[0]<1e-8 and np.max(A@p.x-b)<2e-8
    return l,h
def main():
    print('m R a frac_high E anchor gamma lp low0 high1 highmid low1 violation')
    for m,r in ((32,8),(128,16),(256,32)):
        for v in (8,16,32,64,256):
            a=1/v
            H,lo,hi=mat(m,r,a);P=H[:,0]
            b=float(bound(m,r,1,F(1,v))[0]);e=float(exp_mass(m,r,1,F(1,v)))
            g=np.min(hi[1:]/(1-P[1:]))
            assert b<=1 and np.max(P*b-lo)<1e-10 and np.max((1-P)*g-hi)<1e-10
            for frac in (0.,.001,.01,.03,.1,.25):
                prior=binom.pmf(np.arange(m+1),m,frac)
                l,h=optimize(H,lo,hi,prior)
                er=prior@(1-P*(1-e))
                base=prior@P*b
                alt=base+prior@(1-P)*g
                opt=prior@H@(l+h)
                assert opt+1e-7>=max(alt,er)
                vio=max(np.max(H@l-lo),np.max(H@h-hi))
                print(m,r,a,frac,*['%.8g'%x for x in (er,base,alt,opt,l[0],h[1],h[r//2],l[1],vio)],flush=True)
if __name__=='__main__':main()
