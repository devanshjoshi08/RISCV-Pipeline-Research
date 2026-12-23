from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
def data(tag):
    music=tag.startswith('music')
    h,v=(8,2048)if music else (9,1024)
    a=np.memmap(root/'scratch/rescore'/f'{tag}.bin',mode='r',dtype=[
        (name,'<i4') for name in ['lane','arm','time','H']]+[(key,'<i4',(h,))for key in ['x','y']]+[(key,'<f4',(h,v))for key in ['prev','old','actual']])
    assert np.all(a['H']==h)and np.all(a['time']>0)and np.all(np.any(a['x']!=a['y'],axis=1))
    reg={};d=root/('frontier/music'if music else 'scratch/parler')
    for line in (d/('work/weights.tsv'if music else 'weights.tsv')).read_text().splitlines():
        key,*record=line.split()
        fn,offset,n=record if music else ['model.safetensors',*record]
        reg[key]=d/fn,int(offset),int(n)
    def weight(name):
        path,start,n=reg[name]
        return np.fromfile(path,dtype='<f2'if music else '<f4',offset=start,count=n).astype(np.float32)
    base='decoder.model.decoder.'
    x=np.stack([weight(base+f'embed_tokens.{i}.weight').reshape(-1,1024)[:v] for i in range(h)])
    w=np.stack([weight(f'decoder.lm_heads.{i}.weight').reshape(-1,1024)[:v]for i in range(h)])
    g=weight(base+'layer_norm.weight')
    return a,x,w,g
def probs(s,k=0):
    v=s-s.max(axis=-1,keepdims=True)
    if k:
        cut=np.partition(v,-k,axis=-1)[...,-k,None]
        v[v<cut]=-np.inf
    out=np.exp(v)
    return out/out.sum(-1,keepdims=True)
def score(p,q,n=128):
    # Per-row joint overlap from sqrt(pq) tilting, and exact diagnostics
    # computed before the Monte Carlo estimate.
    rng=np.random.default_rng(562771)
    ind=np.minimum(p,q).sum(-1).prod(-1)
    prod=np.sqrt(p*q)
    bc=prod.sum(-1,dtype=float).prod(-1)
    kl=(p*(np.log(np.maximum(p,1.e-35))-np.log(np.maximum(q,1.e-35)))).sum((-1,-2))
    ell=np.zeros((len(p),n))
    for i in range(len(p)):
        if bc[i]==0:continue
        for h in range(p.shape[1]):
            a=prod[i,h].cumsum(dtype=float)
            s=np.searchsorted(a,rng.random(n)*a[-1],side='right')
            ell[i]+=np.log(p[i,h,s]/q[i,h,s])
    tv=bc*np.exp(-.5*np.abs(ell)).mean(-1)
    return dict(bc=bc,joint=tv,heads=ind,kl=kl)
