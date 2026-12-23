"""Expose all finite bin masses and independently re-evaluate with exact integer scans."""
from fused import *
# Instrument the real two-stage sampler to recover its integer masses.
t=(here/'tile2.metal').read_text()
saved=t.replace('total+=counts[i];','total+=counts[i]; tiles[row*128+i*32+lane]=int(counts[i]);')
expose=mx.fast.metal_kernel(name='direct_expose',input_names=['z','meta','u'],output_names=['mark','tiles'],
    source=saved,compile_options={'math_mode':'safe'})
a=t[t.index('uint t=(row*99+tile)*3;'):t.index('scan=metal::simd_prefix_exclusive_sum(sum);')]
sub='uint gid=thread_position_in_grid.x; uint row=gid/32/99, tile=gid/32%99, lane=gid%32;\n'+a.replace('sum+=bins[i];','weights[(row*99+tile)*512+i*32+lane]=int(bins[i]);')
masses=mx.fast.metal_kernel(name='direct_expose_all',input_names=['z','meta'],output_names=['weights'],
    source=sub,compile_options={'math_mode':'safe'})
def count_table(a):
    b=np.cumsum(a.astype(np.int64),axis=-1)
    d=b[...,-1:]
    assert np.logical_and(d>1<<29,d<1<<31).all()
    u=((b<<24)+d-1)//d
    count=np.diff(u,axis=-1,prepend=0)
    assert (count>=0).all() and (count.sum(-1)==1<<24).all()
    return count
def law(z,u,model,h):
    R=int(z.shape[0])
    assert z.shape==(R,50258)
    meta=reduce_tiles(inputs=[z],grid=(R*99*32,1,1),threadgroup=(128,1,1),
       output_shapes=[(R,99,3)],output_dtypes=[mx.float32])[0]
    v,c=expose(inputs=[z,meta,u],grid=(R*32,1,1),threadgroup=(32,1,1),
       output_shapes=[(R,2),(R,128)],output_dtypes=[mx.int32,mx.int32])
    b=masses(inputs=[z,meta],grid=(R*99*32,1,1),threadgroup=(128,1,1),
       output_shapes=[(R,99,512)],output_dtypes=[mx.int32])[0]
    dense=fused(h,model,u)
    mx.eval(z,b,c,u,v,dense)
    b,c,u,v,z=map(np.asarray,(b,c,u,v,z))
    assert np.array_equal(np.asarray(dense),v)
    # Scans are by lane then by element in each lane.
    ct=count_table(c.reshape(R,4,32).transpose(0,2,1).reshape(R,128))
    bt=count_table(b.reshape(R,99,16,32).transpose(0,1,3,2).reshape(R,99,512))
    tile=(ct.cumsum(-1)<=u[:,0:1]).sum(-1);chosen=tile%4*32+tile//4
    col=(bt[np.arange(R),chosen].cumsum(-1)<=u[:,1:2]).sum(-1)
    picked=chosen*512+col%16*32+col//16
    assert np.array_equal(v[:,0],picked)
    ct=ct.reshape(R,32,4).transpose(0,2,1).reshape(R,128)
    assert not ct[:,99:].any()
    bt=bt.reshape(R,99,32,16).transpose(0,1,3,2).reshape(R,99,512)
    q=(ct[:,:99,None]*bt).reshape(R,-1)
    assert (q.sum(-1)==1<<48).all() and not q[:,50257:].any()
    d=z[:,:50257].astype('d');d-=d.max(-1,keepdims=True)
    p=np.exp(d*1.25);p/=p.sum(-1,keepdims=True)
    r=np.exp(d);r/=r.sum(-1,keepdims=True)
    tv=np.abs(p-q[:,:50257]/2**48).sum(-1)/2
    est=np.clip(np.floor(r[np.arange(R),picked]*(1<<24)+.5),1,1<<24)
    return float(tv.max()),float(tv.mean()),float(np.abs(est-v[:,1]).max()),int((v[:,1]!=est).sum())
def main():
    model=Denoiser(True);tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    texts=(here/'prose.txt').read_text().splitlines()
    print('T lane max_tv mean_tv max_conf_ticket_delta conf_diffs mismatch_logits mismatch_marks')
    @mx.compile
    def project(h,u):return mx.addmm(model.bias,h,model.head.T),fused(h,model,u)
    for T in (128,256):
        for lane in (0,1):
            x,k,u=inputs(T,lane,9723,texts,tok)
            active=mx.argsort(mx.where(x==MASK,k[0],1.e26))
            h=model(x[None,:])[0][active]
            t=u[0][active]
            z,v=project(h[:3*T//4],t[:3*T//4])
            mx.eval(z,v)
            unequal=marks=0
            for w in range(16,3*T//4,16):
                zp,vp=project(h[:w],t[:w]);mx.eval(zp,vp)
                unequal+=np.count_nonzero(np.asarray(zp)!=np.asarray(z)[:w])
                marks+=np.count_nonzero(np.asarray(vp)!=np.asarray(v)[:w])
            print(T,lane,*law(z[:16],t[:16],model,h[:16]),unequal,marks,flush=True)
if __name__=='__main__':main()
