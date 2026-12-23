from paired import *
def numerical():
    T=1<<24
    @mx.compile
    def compare(k,w):
        r=k/w.astype(mx.float32)
        e=k/T
        return r,e,(r<e).astype(mx.int32)
    rng=np.random.default_rng(581931)
    keys=mx.array(rng.exponential(size=1<<20).astype('f'))
    for v in [0,1,2,3,5,64]:
        w=mx.full(keys.shape,T-v,dtype=mx.int32)
        r,e,z=map(np.array,compare(keys,w))
        print('endpoint',v,z.sum(),np.sum(r<e),int((r.view('i')-e.view('i')).min()),int((r.view('i')-e.view('i')).max()),flush=True)
def ledger():
    s=(here/'tile2.metal').read_text()
    s=s.replace('total+=counts[i];','total+=counts[i]; emitted[row*640+lane*4+i]=int(counts[i]);')
    s=s.replace('sum+=bins[i];','sum+=bins[i]; emitted[row*640+128+lane*16+i]=int(bins[i]);')
    s=s.replace('mark[row*2]=int(v);','scalar[row]=p; mark[row*2]=int(v);')
    probe=mx.fast.metal_kernel(name='lawLedger',input_names=['z','meta','u'],output_names=['mark','emitted','scalar'],source=s,compile_options={'math_mode':'safe'})
    tok=Tokenizer.from_file(str(work/'tokenizer.json'));m=Denoiser(True)
    @mx.compile
    def score(z,u):
        proj=mx.addmm(m.bias,z,m.head.T)
        return proj,fused(z,m,u)
    for N in (128,256):
        rng=np.random.default_rng(169425+N)
        for lane in [0,2]:
            ids,keys,u=inputs(N,lane,942701,texts,tok)
            for n in (3*N//4,3*N//4-17,33):
                x=mx.where((mx.arange(N)<N-n)&(ids==MASK),mx.array(rng.integers(MASK,size=N,dtype='i')),ids)
                d=mx.argsort(mx.where(x==MASK,keys[1],1.e26))[:size(n)]
                h=m(x[None])[0][d];deck=u[1][d]
                z,marks=score(h,deck);mx.eval(z,marks)
                for r in (16,32):
                    zp,v=score(h[:r],deck[:r]);mx.eval(zp,v)
                    assert np.array_equal(np.array(z[:r]),np.array(zp))
                    assert np.array_equal(np.array(marks[:r]),np.array(v))
                R=size(n)
                meta=reduce_tiles(inputs=[z],grid=(R*99*32,1,1),threadgroup=(128,1,1),output_shapes=[(R,99,3)],output_dtypes=[mx.float32])[0]
                a,b,p=probe(inputs=[z,meta,deck],grid=(R*32,1,1),threadgroup=(32,1,1),output_shapes=[(R,2),(R,640),(R,)],output_dtypes=[mx.int32,mx.int32,mx.float32])
                mx.eval(a,b,p)
                a,b,p,u0,z=map(np.array,(a,b,p,deck,z))
                assert np.array_equal(a,np.array(marks))
                def choose(bins,draw):
                    bins=bins.astype('int64')
                    c=bins.cumsum(1)
                    assert (bins>=0).all()and (c[:,-1]>0).all() and (c[:,-1]<2**31).all()
                    rank=(draw*c[:,-1])>>24
                    return (c<=rank[:,None]).sum(1)
                k=choose(b[:,:128],u0[:,0]);t=(k%4)*32+k//4
                j=choose(b[:,128:],u0[:,1]);v=t*512+j//16+32*(j%16)
                assert np.all(v<MASK) and np.array_equal(v,a[:,0])
                conf=np.clip(p*float(1<<24)+np.float32(.5),1,1<<24).astype('i')
                assert np.array_equal(a[:,1],conf)
                d=z[:,:MASK].astype(float);d-=d.max(1,keepdims=True)
                ref=np.exp(d[np.arange(R),v])/np.exp(d).sum(1)
                ideal=np.clip(np.floor(ref*(1<<24)+.5),1,1<<24)
                print('position',N,lane,n,R,np.count_nonzero(ideal!=conf),int(np.max(np.abs(ideal-conf))),flush=True)
if __name__=='__main__':numerical();ledger()
