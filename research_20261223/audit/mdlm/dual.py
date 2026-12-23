from panel import paths
from two import *
from hashlib import sha256
def build(m,n,debug=False):
    batch=mx.arange(2,dtype=mx.int32)
    seq=mx.arange(n,dtype=mx.int32)[None,:]
    def put(x,pos,val,on):return mx.where((seq==pos[:,None])&on[:,None],val[:,None],x)
    def pick(c,u):return locate(c,u[:,None])
    def ar2(ids,t,w,u,e):
        i=w[batch,t]
        p=law(m.scores(m(ids)[batch,i]))
        out=put(ids,i,pick(p,u[batch,t]),t<e)
        r=out,mx.minimum(t+1,e)
        return (*r,p)if debug else r
    def first(ids,t,w,u,e):
        h=m(ids)
        i,j=w[:,0],w[:,1]
        c=law(m.scores(mx.concatenate([h[batch,i],h[batch,j]])))
        out=put(ids,i,pick(c[:2],u[:,0]),t<e)
        r=out,mx.minimum(t+1,e),c[2:]
        return (*r,c)if debug else r
    def wave(ids,t,q,w,u,e):
        i,j,k=(w[batch,t+d]for d in (0,1,2))
        ticket=u[batch,t];x=pick(q,ticket)
        trial=put(ids,i,x,t<e)
        h=m(mx.concatenate([ids,trial]))
        c=mx.concatenate([law(m.scores(mx.concatenate(pair))) for pair in [(h[batch,i],h[batch+2,j]),(h[batch+2,k],h[batch,j])]])
        a=mx.stack([couple(q[b],c[b],ticket[b],x[b])for b in range(2)])
        hit=(a==x)&(t+1<e)
        b=pick(c[2:4],u[batch,t+1])
        out=put(put(ids,i,a,t<e),j,b,hit)
        r=out,mx.minimum(e,t+1+hit.astype(mx.int32)),mx.where(hit[:,None],c[4:6],c[6:8])
        return (*r,c,trial)if debug else r
    return tuple(mx.compile(f)for f in (ar2,first,wave))
def make(tok,n,lanes):
    inp=[case(tok,n,l,776529)for l in lanes]
    arrays=[mx.stack(vals) for vals in zip(*(a[0] for a in inp))]
    mx.eval(arrays)
    return tuple(arrays),inp
def check(m,tok,n,lanes):
    ar2,first,wave=build(m,n,True)
    (x,w,u,e),inp=make(tok,n,lanes)
    @mx.compile
    def direct(row,i):
        z=m(row[None])[0,i]
        return law(m.scores(mx.stack([z,z]))[0])
    count=viol=0
    def checkrow(c,x,i):
        nonlocal count,viol
        for b in range(2):
            a=np.array(c[b]);d=np.array(direct(x[b],i[b]))
            if not np.array_equal(a,d):
                print('diff',n,count,np.sum(a!=d),np.max(np.abs(a-d)))
                viol+=1
            count+=1
    t=mx.zeros((2,),dtype=mx.int32)
    z,r,c=ar2(x,t,w,u,e)
    checkrow(c,x,w[:,0])
    a=first(x,t,w,u,e)
    for j in [0,1]:checkrow(a[3][j*2:],x,w[:,j])
    assert np.array_equal(np.array(a[0]),np.array(z))
    x,t,q=a[:3]
    batch=mx.arange(2,dtype=mx.int32)
    while np.any(np.array(e)>np.array(t)):
        out,r,s,c,h=wave(x,t,q,w,u,e)
        mx.eval(out,r,s,c,h)
        for j,(row,off)in enumerate([(x,0),(h,1),(h,2),(x,1)]):checkrow(c[2*j:],row,w[batch,t+off])
        x,t,q=out,r,s
    print('rows',n,lanes,count,viol,flush=True)
    assert not viol
def context():
    assert os.environ['MLX_ENABLE_TF32']=='0'
    mx.set_cache_limit(320*1024**2)
    return Denoiser(True),Tokenizer.from_file(str(work/'tokenizer.json'))
if __name__=='__main__':
    m,tok=context()
    for n in [64,128]:check(m,tok,n,[8,9])
