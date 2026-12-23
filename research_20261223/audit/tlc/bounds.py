from paired import *
@mx.compile
def cmp(k,w):
    r=k/w.astype(mx.float32)
    e=k/(1<<24)
    return mx.sum(r<e),mx.min(r-e)
def check():
    T=1<<24
    # Every positive normalized mantissa at exponent zero.
    key=mx.array(np.arange(0x3f800000,0x40000000,dtype='u4').view('f'))
    for offset in tuple(range(10))+(16,31):
        weight=mx.full(key.shape,T-offset,dtype=mx.int32)
        v,r=cmp(key,weight);mx.eval(v,r)
        print('mantissas',offset,len(key),v.item(),r.item(),flush=True)
        assert not v.item()
    weight=mx.arange(1,T+1,dtype=mx.int32)
    for k in [1.,1.1,1.414,1.95]:
        v,r=cmp(mx.full(weight.shape,k,dtype=mx.float32),weight)
        mx.eval(v,r);print('weights',k,len(weight),v.item(),r.item(),flush=True)
        assert not v.item()
def shapes():
    model=Denoiser(True)
    rng=np.random.default_rng(214901)
    @mx.compile
    def run(x,u):
        return mx.addmm(model.bias,x,model.head.T),fused(x,model,u)
    for n in (256,512,768,1024):
        ids=mx.array(np.where(np.arange(n)<n//4,rng.integers(MASK,size=n),MASK).astype('i'))
        order=mx.array(rng.permutation(np.arange(n//4,n)).astype('i'))
        u=mx.array(rng.integers(TOTAL,size=(3*n//4,2),dtype='i'))
        pos=model(ids[None])[0][order]
        z,c=run(pos,u);mx.eval(z,c)
        for k in [16,32,64,96]:
            y,t=run(pos[:k],u[:k]);mx.eval(y,t)
            a=np.array(y).astype('f')-np.array(z[:k]).astype('f')
            b=np.array(t)-np.array(c[:k])
            print('projection',n,k,np.count_nonzero(a),np.max(np.abs(a)),np.count_nonzero(b[:,0]),np.count_nonzero(b[:,1]),flush=True)
            del y,t,a,b
        del z,c,pos
if __name__=='__main__':
    mx.set_cache_limit(240*1024**2)
    check();shapes()
