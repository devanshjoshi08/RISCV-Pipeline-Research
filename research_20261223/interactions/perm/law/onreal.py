"""Train thresholds on first three texts, report next three, no held-out adaptation."""
import numpy as np
from binary import mat,optimize
from exact import bound,F
def evaluate(w,r=16):
    m=w.shape[1]
    rng=np.random.default_rng(7311+m)
    x=rng.exponential(size=(len(w),64,m))
    exp=(np.min(x/w[:,None,:],axis=2)<np.partition(x,r,axis=2)[:,:,r]).mean(axis=1)
    n=len(w)//2
    records=[]
    for a in (1/1024,1/256,1/128,1/64,1/32,.04,1/16,1/8,1/4,.4,.6,.8,.95):
        H,lo,hi=mat(m,r,a)
        k=(w>a).sum(axis=1)
        L=np.where(w<=a,w,0).sum(axis=1)/np.maximum(1,m-k)/a
        U=np.where(w>a,w,0).sum(axis=1)/np.maximum(1,k)
        x0=np.bincount(k[:n],weights=L[:n],minlength=m+1)/n
        x1=np.bincount(k[:n],weights=U[:n],minlength=m+1)/n
        l,h=optimize(H,lo,hi,np.stack((x0,x1)))
        beta=float(bound(m,r,1,F(str(a)))[0])
        base=L*H[k,0]*beta
        opt=L*(H@l)[k]+U*(H@h)[k]
        records.append([a,base[:n].mean(),base[n:].mean(),opt[:n].mean(),opt[n:].mean()])
    a,_,base,_,_=max(records,key=lambda q:q[1])
    b,_,_,_,opt=max(records,key=lambda q:q[3])
    return [a,b,w[n:].mean(),exp[:n].mean(),exp[n:].mean(),base,opt]
data=np.load('real.npz')
print('m R Tpos a_base a_lp mean_w exp_fit exp_test base_test lp_test')
for m in (32,64,96,127):
    w=np.vstack([data[f'case{i}_{m}'] for i in range(6)])
    for r in (8,16):
        for t in (.5,1.,2.):
            print(m,r,t,*['%.6f'%p for p in evaluate(w**(1/t),r)],flush=True)
