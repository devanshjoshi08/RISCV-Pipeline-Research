from pathlib import Path
import ctypes as C,csv,sys
import numpy as np
from itertools import permutations
D=Path(__file__).resolve().parent
lib=C.CDLL(str(D/'ferrers.tmp'))
P=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
U=np.ctypeslib.ndpointer(dtype=np.uint64,ndim=1,flags='C_CONTIGUOUS')
count=lib.check_counts;count.argtypes=[P,C.c_int,C.c_double,P,P,U];count.restype=None
estimate=lib.estimate_keys;estimate.argtypes=[P,P,P,C.c_int,C.c_int,C.c_int,C.c_uint64,P];estimate.restype=None
def validate():
    rng=np.random.default_rng(636)
    total=0
    for n in range(1,8):
        inds=np.array(list(permutations(range(n))))
        for it in range(300):
            w=rng.uniform(.01,1.,n);v=rng.uniform(.01,1.,n)
            if it%7==0:v=w
            if it%11==0:v=np.ones(n)
            ee=np.sort(rng.exponential(size=n+1))
            tau=ee[n] if it%4 else np.inf
            e=ee[:n];a=e[inds]/w;b=e[inds]/v
            d=a.argmin(axis=1);s=b.argmin(axis=1)
            left=a.min(axis=1)<=tau;right=b.min(axis=1)<=tau;eligible=left&right
            obs=np.zeros(3*n+2,dtype='u8');count(e,n,tau,w,v,obs)
            hist=lambda f:np.bincount(f,minlength=n)
            exp=np.r_[hist(d[eligible]),hist(s[eligible]),hist(d[eligible&(d==s)]),left.sum(),right.sum()]
            assert np.array_equal(obs,exp),(obs,exp)
            total+=len(inds)
    print('certified counts pass',total,'assignments')
def panel(reps,stride,cases,ks):
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('case,t,m,age,R,reps,p_cert,q_cert,both_cert,both_and_agree,token_gain,pos_gain,mcse,mean_rows,base,coupled,dense'.split(','))
    for case in cases:
        d=np.load(D/f'stats-{case}.npz');r=list(csv.DictReader(open(D/f'v{case}.csv')))
        assert len(r)==len(d['t'])
        for i,row in enumerate(r):
            t,m,age=[int(row[k]) for k in ('t','m','age')]
            if (t-age)%stride or m<2:continue
            for R in ks:
                n=min(m,R)
                w,v,o=d['d'][i,:,:m]
                a=np.zeros(7)
                seed=((case*512+t)*16+age)*32+n+55001
                estimate(w,v,o,m,n,reps,seed,a)
                b=float(row['race']);u=float(row['joint']);s=a[4]
                se=np.sqrt(max(0,a[6]-a[4]**2)/(reps-1))
                assert b+s<=u+7*se+1e-6
                out.writerow([case,t,m,age,R,reps,*['%.10g'%x for x in (*a[:6],se,n+(m-n)*(1-a[0]),b,b+s,u)]])
            if i%8==0:sys.stdout.flush()
if __name__=='__main__':
    if len(sys.argv)==1:validate()
    else:panel(int(sys.argv[1]),int(sys.argv[2]),map(int,sys.argv[3]),list(map(int,sys.argv[4:])))
