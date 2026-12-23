"""Two-state masked diffusion verifier with one-shot readout of both possible frontiers."""
import os,sys,csv,time,random
from tickets import *
from paths import setup
from functools import partial

def create(m,n,style,debug=False):
    grid=mx.arange(n,dtype=mx.int32)
    def insert(ids,i,v):return mx.where(grid==i,v,ids)
    def first(ids,positions,coins):
        h=m(ids[None])[0]
        q=law(m.scores(h[positions[:2]]))
        y=locate(q[0],coins[0])
        return insert(ids,positions[0],y),mx.array(1,dtype=mx.int32),q[1]
    def direct(ids,t,positions,coins):
        i=positions[t]
        z=m(ids[None])[0]
        width=1 if style=='ar1'else 2
        h=z[mx.broadcast_to(i,(width,))]
        p=law(m.scores(h)[0])
        val=locate(p,coins[t])
        return insert(ids,i,val),t+1
    def wave(ids,t,q,positions,coins,end):
        i=positions[t];j=positions[t+1];k=positions[t+2]
        u=coins[t]
        x=locate(q,u)
        trial=insert(ids,i,x)
        h=m(mx.stack([ids,trial]))
        if style.startswith('serial'):
            z=mx.stack([h[0,i],h[1,j]])
        elif style=='furthest':
            z=mx.stack([h[0,i],h[1,j],h[1,k]])
        else:
            z=mx.stack([h[0,i],h[1,j],h[1,k],h[0,j]])
        p=law(m.scores(z))
        a=couple(q,p[0],u,x)
        hit=(a==x)&(t+1<end)
        b=locate(p[1],coins[t+1])
        now=insert(ids,i,a)
        out=mx.where(hit,insert(now,j,b),now)
        if style.startswith('serial'):
            read=h[hit.astype(mx.int32),mx.where(hit,k,j)]
            nextq=law(m.scores(read[None] if style=='serial' else mx.stack([read,read]))[0])
        else:
            nextq=mx.where(hit,p[2],p[1 if style=='furthest'else 3])
        ret=(out,t+1+hit.astype(mx.int32),nextq)
        if debug:return ret+(p,h,x,a,b)
        return ret
    return (first,direct,wave)if debug else tuple(mx.compile(f)for f in (first,direct,wave))

def case(tok,n,lane,seed):
    ids,where,times,_,total=setup(tok,lane,n)
    where=np.append(where,np.zeros(4,dtype=int)).astype(np.int32)
    coins=np.random.default_rng([seed,lane,n]).integers(TOTAL,size=len(where),dtype=np.int32)
    # Keep coins independent across positions. A position previously used
    # as a speculative bonus is not observed when that branch fails.
    def dev(a):return mx.array(a,dtype=mx.int32)
    inputs=dev(ids),dev(where),dev(coins),dev(total)
    mx.eval(inputs)
    return inputs,total,n-(16 if n==64 else 32)-total

def verify(m,ids,where,t,coin,p,chosen,q,trial,bonus):
    def golden(row,i):
        h=m(row[None])[0];sel=mx.stack([i,i])
        return np.array(law(m.scores(h[sel]))[0])
    P=golden(ids,where[t]);Q=np.asarray(q)
    assert np.array_equal(P,np.array(p[0]))
    x=int(np.searchsorted(Q,coin,'right'))
    assert x==trial
    r=np.diff(np.r_[0,Q]);s=np.diff(np.r_[0,P])
    rank=coin-(Q[x]-r[x])
    if rank<s[x]:y=x
    else:
        neg=int(np.maximum(r-s,0)[:x].sum())
        y=np.searchsorted(np.maximum(s-r,0).cumsum(),neg+rank-s[x],'right')
    assert chosen==y,(x,chosen,y)
    nxt=mx.where(mx.arange(ids.size)==where[t],x,ids)
    zb=golden(nxt,where[t+1])
    assert np.array_equal(zb,np.asarray(p[1]))

def run(m,func,what,inp,sync=1,check=False):
    (ids,w,u,end),total,rest=inp
    first,direct,wave=func
    start=time.perf_counter();calls=0
    if total==0:
        # The finite event tape can be empty. Only the terminal fill is due.
        t=mx.array(0,dtype=mx.int32)
    elif what.startswith('ar'):
        t=mx.array(0,dtype=mx.int32)
        for j in range(total):
            ids,t=direct(ids,t,w,u)
            if (j+1)%sync==0:mx.async_eval(ids,t)
        calls=total
    else:
        ids,t,q=first(ids,w,u);calls=1
        done=1
        while done<total:
            count=min(sync,(total-done+1)//2)
            for _ in range(count):
                old=ids,t,q
                ret=wave(ids,t,q,w,u,end)
                ids,t,q=ret[:3];calls+=1
                if check:
                    p,h,x,y,z=ret[3:]
                    mx.eval(ret)
                    at=old[1].item()
                    verify(m,old[0],w,at,u[at].item(),p,y.item(),old[2],x.item(),z.item())
                    user=ids[w[at]].item()
                    assert user==y.item()
                    if t.item()==at+2:assert ids[w[at+1]].item()==z.item()
                if count>1:mx.async_eval(ids,t,q)
            done=t.item()
        assert done==total
    if rest:
        idx=w[total:total+rest]
        z=m(ids[None])[0,idx]
        val=mx.argmax(m.scores(z),axis=-1).astype(mx.int32)
        ids=ids.at[idx].add(val-MASK);calls+=1
    mx.eval(ids)
    actual=np.array(ids)
    ms=(time.perf_counter()-start)*1000
    assert np.max(actual)<MASK and np.min(actual)>=0 and t.item()==total
    return actual,calls,ms

def smoke():
    mx.set_cache_limit(240*1024**2)
    tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    m=Denoiser(True)
    for n in [64,128]:
        a=case(tok,n,0,17877)
        (i,w,u,_),_,_=a
        # Restrict to a small full suffix while validating padded last-wave behavior.
        a=(i,w,u,mx.array(9,dtype=mx.int32)),9,n-(16 if n==64 else 32)-9
        for s in ['ar1','ar2','joined','serial','serial2','furthest']:
            val,c,t=run(m,create(m,n,s,True),s,a,1,True)
            for g in [1,4]:
                b,k,elapsed=run(m,create(m,n,s),s,a,g,False)
                print(n,s,g,c,k,int(t),int(elapsed),np.sum(val!=b),flush=True)
                assert c==k and np.array_equal(val,b)
if __name__=='__main__':smoke()
