import ctypes as C,sys,math,csv
from itertools import combinations,product
from pathlib import Path
from fractions import Fraction as F
import numpy as np
D=Path(__file__).resolve().parent
lib=C.CDLL(str(D/'marginal.tmp'))
V=np.ctypeslib.ndpointer(dtype='f8',ndim=1,flags='C_CONTIGUOUS')
I=np.ctypeslib.ndpointer(dtype='i4',ndim=1,flags='C_CONTIGUOUS')
count=lib.check_dp;count.argtypes=[V,C.c_int,I,C.c_int,V];count.restype=None
estimate=lib.estimate_dp;estimate.argtypes=[V,V,V,C.c_int,C.c_int,C.c_int,C.c_uint64,V];estimate.restype=None
def recur(w,H):
    m=len(w);W=sum(w)
    out=[F(0) for i in w];fail=F(0)
    def walk(a,S):
        nonlocal fail
        if not a:return
        den=m-len(S)+sum(w[j] for j in S)
        for i in S:out[i]+=a*w[i]/den
        b=a*(m-len(S))/den
        if not b:return
        if S==H:fail+=b;return
        for j in H-S:
            out[j]+=b*w[j]/len(H-S)
            walk(b*(1-w[j])/len(H-S),S|{j})
    walk(F(1),set())
    assert sum(out)+fail==1
    rem=set(range(m))-H
    tail=[F(0) for i in w]
    for j in rem:
        tail[j]+=fail*w[j]/len(rem)
        for i in range(m):tail[i]+=fail*(1-w[j])/len(rem)*w[i]/W
    assert sum(tail)==fail
    p=np.array([1-fail]+[v/(1-fail) if fail<1 else 0 for v in out]+[v/fail if fail else 0 for v in tail],dtype='f8')
    return [x+y for x,y in zip(out,tail)],p
def exact():
    rows=0;sets=0
    for m in range(2,5):
        for w in product([F(0),F(1,3),F(3,4),F(1)],repeat=m):
            W=sum(w)
            if not W:continue
            for R in range(1,m+1):
                total=[F(0)]*m
                for h in combinations(range(m),R):
                    pred,p=recur(w,set(h))
                    z=np.zeros(len(p))
                    count(np.array(w,dtype='f8'),m,np.array(h,dtype='i4'),R,z)
                    if not p[0]:z[1:1+m]=0
                    if p[0]==1:z[m+1:]=0
                    assert np.max(abs(z-p))<1.e-11,(w,h,p,z)
                    total=[x+y for x,y in zip(total,pred)]
                    sets+=1
                assert total==[math.comb(m,R)*x/W for x in w],(m,R,w,total)
                rows+=1
    print('exact',rows,'models x K,',sets,'subset rows')
def panel(reps,stride,cases,ks):
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('case,t,m,age,R,reps,p_cert,q_cert,both_cert,pos_match,two_stage,dense_two,mcse,mean_rows,base,dense'.split(','))
    for case in cases:
        d=np.load(D/f'stats-{case}.npz');r=list(csv.DictReader(open(D/f'v{case}.csv')))
        assert len(r)==len(d['t'])
        for i,row in enumerate(r):
            t,m,age=[int(row[k]) for k in ('t','m','age')]
            if (t-age)%stride or m<2:continue
            for R in ks:
                n=min(m,R);w,v,o=d['d'][i,:,:m]
                a=np.zeros(7);seed=((case*512+t)*16+age)*32+n+55001
                estimate(w,v,o,m,n,reps,seed,a)
                b=float(row['race']);u=float(row['joint'])
                se=np.sqrt(max(0,a[6]-a[4]**2)/(reps-1))
                assert a[4]<=u+7*se+1e-6
                out.writerow([case,t,m,age,R,reps,*['%.10g'%x for x in (*a[:6],se,n+(m-n)*(1-a[0]),b,u)]])
            if i%8==0:sys.stdout.flush()
if __name__=='__main__':
    if len(sys.argv)==1:exact()
    else:panel(int(sys.argv[1]),int(sys.argv[2]),map(int,sys.argv[3]),list(map(int,sys.argv[4:])))
