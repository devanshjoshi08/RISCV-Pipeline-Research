from mdlm import *
TOTAL=1<<24
def law(scores):
    # Quantize with an integer prefix scan, then a monotone fixed-size CDF.
    # Every raw row contains at least one nonzero class and sums near 2^30.
    p=mx.softmax(scores.astype(mx.float32),axis=-1,precise=True)
    bins=mx.cumsum((p*(1<<30)).astype(mx.int32),axis=-1)
    w=mx.round((bins.astype(mx.float32)/bins[...,-1:].astype(mx.float32))*TOTAL).astype(mx.int32)
    # Compiled floating-point division can overshoot the exact endpoint.
    # Bound every cumulative count, mechanically enforce nondecreasing
    # order, and give the finite law an exact cardinality.
    s=mx.cummax(mx.clip(w[...,:-1],0,TOTAL),axis=-1)
    return mx.concatenate([s,mx.full_like(w[...,-1:],TOTAL)],axis=-1)
def locate(c,u):return mx.sum(c<=u,axis=-1).astype(mx.int32)
def take(c,i):return mx.take(c,i,axis=-1)
def dif(c):
    return c-mx.concatenate([mx.zeros_like(c[...,:1]),c[...,:-1]],axis=-1)
def couple(q,p,u,x):
    # X selected by source ticket u. Return a Y at its exact target mass.
    # Common ranks stay fixed, other input tickets follow the increasing
    # correspondence between negative and positive excess ranks.
    a=dif(q);b=dif(p)
    ox=take(a,x)
    match=mx.minimum(ox,take(b,x))
    leftover=u-take(q,x)+ox-match
    from_p=mx.cumsum(mx.maximum(b-a,0),axis=-1)
    # For x in negative excess, positive and negative totals strictly
    # preceding x differ by the difference in their original CDFs.
    total=take(from_p,x)-take(p,x)+take(q,x)
    rank=total+leftover-ox+match
    return mx.where(leftover<0,x,locate(from_p,rank))
def check():
    rng=np.random.default_rng(9127)
    ncases=0;total=0
    for k in [2,3,5,17,100]:
        for i in range(25):
            t=int(rng.integers(1,75))
            q=np.bincount(rng.integers(k,size=t),minlength=k)
            p=np.bincount(rng.integers(k,size=t),minlength=k)
            a,b=mx.array(q.cumsum().astype('i')),mx.array(p.cumsum().astype('i'))
            u=mx.arange(t);x=locate(a[None,:],u[:,None])
            # Score one source at a time, matching execution in the graph.
            y=mx.stack([couple(a,b,u[j],x[j])for j in range(t)])
            x,y=np.array(x),np.array(y)
            assert np.array_equal(np.bincount(y,minlength=k),p)
            assert np.sum(x==y)==np.minimum(q,p).sum()
            ncases+=1;total+=t
    print('exact',ncases,total)
if __name__=='__main__':check()
