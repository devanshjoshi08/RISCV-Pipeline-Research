from race import sequence,MDLM,bos,mask,torch,np,weights
import sys,csv,ctypes as C
from pathlib import Path
D=Path(__file__).resolve().parent
lib=C.CDLL(str(D/'marginal.tmp'))
V=np.ctypeslib.ndpointer(dtype='f8',ndim=1,flags='C_CONTIGUOUS')
estimate=lib.estimate_joint
estimate.argtypes=[V,V,V,C.c_int,C.c_int,C.c_int,C.c_int,C.c_uint64,V];estimate.restype=None
def curves(p,q):
    r=np.empty((len(p),3,mask),dtype='f8')
    for i,(a,b) in enumerate(zip(p,q)):
        assert a.min()>0 and b.min()>0
        ratio=a.astype('f8')/b
        order=ratio.argsort()
        r[i,0]=ratio[order]
        r[i,1]=a[order].cumsum(dtype='f8')
        r[i,2]=b[order].cumsum(dtype='f8')
    return r.ravel()
def probe(case,reps,stride,ks):
    data=list(csv.DictReader(open(D/f'v{case}.csv')))
    info=data[0];seed=int(info['seed']);T=int(info['T']);scheme=info['scheme'];name=info['context']
    rng=np.random.default_rng(seed);ids=sequence(name,T);mdl=MDLM();records=[];t=0
    by={(int(r['t']),int(r['age'])):r for r in data}
    out=csv.writer(sys.stdout,lineterminator='\n')
    while True:
        rem=np.flatnonzero(ids[0].numpy()==mask);m=len(rem)
        if not m:break
        h=mdl.hidden(ids)[0];p=mdl.head(h[rem])[:,:mask].softmax(-1).numpy()
        w=weights(p,scheme)
        for age in (1,4):
            if len(records)<age or (t-age)%stride or m<2:continue
            r=by[t,age]
            assert int(r['m'])==m and abs(w.sum()-float(r['W']))<1.e-7
            prev,q=records[-age];j=np.searchsorted(prev,rem)
            assert (prev[j]==rem).all()
            q=q[j];v=weights(q,scheme)
            cv=curves(p,q)
            for R in ks:
                n=min(m,R)
                a=np.zeros(8)
                s=((case*512+t)*16+age)*32+n+55001
                estimate(w,v,cv,mask,m,n,reps,s,a)
                assert abs(a[7]-float(r['joint']))<1e-7
                se=np.sqrt(max(0,a[5]-a[4]**2)/(reps-1))
                assert a[4]<=a[7]+7*se+1.e-6
                out.writerow([case,t,m,age,R,reps,*['%.10g'%x for x in (*a[:5],se,*a[6:],n+(m-n)*(1-a[0]),n+(m-n)*(1-a[1]),float(r['race']))]])
            del cv
        records.append((rem,p));records=records[-4:]
        d=(rng.exponential(size=m)/w).argmin()
        ps=p[d].astype('f8');ps/=ps.sum()
        ids[0,int(rem[d])]=int(rng.choice(mask,p=ps))
        t+=1;sys.stdout.flush()
if __name__=='__main__':
    print('case,t,m,age,R,reps,p_cert,q_cert,both_cert,two_stage,joint_sparse,mcse,mixed_upper,dense,p_rows,q_rows,base')
    for case in map(int,sys.argv[3]):probe(case,int(sys.argv[1]),int(sys.argv[2]),list(map(int,sys.argv[4:])))
