"""Cost and acceptance screens for normalized, confidence-guided CTMC."""
from mdlm import MDLM,bos,mask,home,torch,np
from tokenizers import Tokenizer
import csv,sys
def sequence(name,T):
    prompts=dict(unconditional='',science='Water freezes at',code='def merge_sorted_lists(a, b):\n    ')
    tok=Tokenizer.from_file(str(home/'tokenizer.json'))
    v=tok.encode(prompts[name],add_special_tokens=False).ids
    assert all(0<=u<bos for u in v)
    return torch.tensor([[bos]+v+[mask]*(T-1-len(v))])
def weights(p,scheme):
    conf=np.amax(p,axis=-1).astype('f8')
    if scheme=='mean':return np.ones(len(p),'f8')
    if scheme=='conf':return conf
    if scheme=='square':return conf**2
    if scheme=='sqrt':return np.sqrt(conf)
    if scheme=='soft':return np.exp(5*(conf-1))
    if scheme=='floor':return .125+.875*conf
    raise ValueError(scheme)
def race(w,v,overlap):
    p=w/w.sum();q=v/v.sum()
    # Conditional probability the same exponential winner serves both laws.
    d=1/np.maximum(p[:,None]/p[None,:],q[:,None]/q[None,:]).sum(axis=0)
    c=1/(1+w.sum()-w)
    return d@overlap,d.sum(),c.sum()
def bucket_dist(weights):
    # One integral per index. Gauss-Legendre quadrature exact for degree B-1.
    B=weights.shape[1]
    xx,ww=np.polynomial.legendre.leggauss((B+1)//2)
    psi=np.ones_like(weights)
    integral=np.zeros_like(weights)
    for t,w in zip((xx+1)/2,ww/2):
        f=1-(1-t)*weights
        integral+=w*f.prod(axis=1)[:,None]/f
    a=weights*integral
    assert np.allclose(a.sum(axis=1),1-(1-weights).prod(axis=1),rtol=1.e-9,atol=1.e-14)
    return a
def bucket(w,v,overlap,B,rng,N):
    m=len(w)
    ids=rng.integers(m,size=(N,B))
    a=bucket_dist(w[ids]);b=bucket_dist(v[ids])
    sa=a.sum(axis=1);sb=b.sum(axis=1)
    # Use identical U to gate buckets, then share conditional candidate ordinal.
    h=np.minimum(a/sa[:,None],b/sb[:,None])
    value=((h*overlap[ids]).sum(axis=1)*np.minimum(sa,sb)).sum()/np.maximum(sa,sb).sum()
    cost=B/(1-(1-w.mean())**B)
    return value,cost
def emit(T,scheme,name,seed):
    rng=np.random.default_rng(seed);probe=np.random.default_rng(seed+1793)
    ids=sequence(name,T);mdl=MDLM()
    records=[];summary=[]
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('context,T,scheme,seed,t,m,age,confmax,confmean,W,uniform_overlap,joint,pos_max,pos_race,race,rows,reject1,bucket2,rows2,bucket4,rows4,bucket8,rows8'.split(','))
    t=0
    while True:
        remaining=np.flatnonzero(ids[0].numpy()==mask);m=len(remaining)
        if not m:break
        h=mdl.hidden(ids)[0]
        p=mdl.head(h[remaining])[:,:mask].softmax(-1).numpy()
        assert p.shape==(m,mask)
        w=weights(p,scheme);conf=weights(p,'conf')
        assert (w>0).all() and (w<=1).all()
        for age in (1,4):
            if len(records)<age:continue
            prev,prev_p=records[-age];k=np.searchsorted(prev,remaining)
            assert (prev[k]==remaining).all()
            q=prev_p[k]
            v=weights(q,scheme)
            oo=np.minimum(p,q).sum(axis=1,dtype='f8')
            pm=w/w.sum();qm=v/v.sum()
            joint=np.minimum(p*pm[:,None],q*qm[:,None]).sum()
            posmax=np.minimum(pm,qm).sum()
            a,posrace,cost=race(w,v,oo)
            assert a<=joint+1.e-6 and posrace<=posmax+1.e-9 and a<=posrace+1.e-6
            r=np.minimum(w,v)@oo/np.maximum(w,v).sum()
            summary.append((t,m,age,w,v,oo))
            b=[e for B in (2,4,8) for e in bucket(w,v,oo,B,probe,2048)]
            out.writerow([name,T,scheme,seed,t,m,age,*['%.10g'%v for v in (max(conf),conf.mean(),w.sum(),oo.mean(),joint,posmax,posrace,a,cost,r,*b)]])
        records.append((remaining,p));records=records[-4:]
        d=(rng.exponential(size=m)/w).argmin()
        ps=p[d].astype('f8');ps/=ps.sum()
        ids[0,int(remaining[d])]=int(rng.choice(mask,p=ps))
        t+=1
        if t%8==0:sys.stdout.flush()
    if len(sys.argv)>5:
        np.savez_compressed(sys.argv[5],t=np.array([r[0] for r in summary]),m=np.array([r[1] for r in summary]),age=np.array([r[2] for r in summary]),
            d=np.stack([np.pad(np.stack(r[3:]),((0,0),(0,T-r[1]))) for r in summary]))
if __name__=='__main__':emit(int(sys.argv[1]),sys.argv[2],sys.argv[3],int(sys.argv[4]))
