"""Conditional TLC head timing. Timed after state computation, before next update."""
import sys,time,random,csv
from pathlib import Path
D0=Path(__file__).resolve().parent
sys.path.insert(0,str(D0.parents[1]/'order'))
from mdlm import Denoiser,mx,np,BOS,MASK,Tokenizer,work
from tickets import law,TOTAL

def benchmark(reps,half):
    floating="--float" in sys.argv
    model=Denoiser(bool(half))
    mx.set_cache_limit(256*1024**2)
    tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    texts=(D0/'prose.txt').read_text().splitlines()
    base=np.array([[BOS]+tok.encode(s,add_special_tokens=False).ids[:127] for s in texts],dtype='i')
    assert base.shape==(3,128)
    rng=np.random.default_rng(51833 if floating else 28831)
    ordering=random.Random(52003)
    @mx.compile
    def project(h,idx,u):
        z=model.scores(h[idx])
        p=mx.softmax(z,axis=-1,precise=True)
        if floating:
            c=mx.cumsum(mx.softmax(z*1.25,axis=-1,precise=True),axis=-1)
            v=mx.minimum(mx.sum(c<=u[:,None]*(c[:,-1:]/TOTAL),axis=-1),MASK-1).astype(mx.int32)
        else:
            c=law(z*1.25)
            v=mx.sum(c<=u[:,None],axis=-1).astype(mx.int32)
        sc=mx.take_along_axis(p,v[:,None],axis=-1)[:,0]
        w=mx.maximum(mx.round(sc*TOTAL),mx.array(1.)).astype(mx.int32)
        return mx.stack([v,w],axis=-1)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('half,m,doc,rep,method,R,ms,rows,stage2,winning_rank,token,confidence,wrong_token,wrong_conf,wrong_rows'.split(','))
    for m in ((96,64,24) if floating else (64,96,24)):
        act=np.stack([rng.permutation(np.arange(1,128,dtype='i'))[:m] for _ in range(3)])
        x=base.copy()
        for i in range(3):x[i,act[i]]=MASK
        h=model(mx.array(x));ht=[mx.contiguous(h[i]) for i in range(3)]
        mx.eval(ht)
        widths=(8,16) if m%16==0 else (4,8)
        jobs=[('dense',m)]+[(name,r) for r in widths for name in ('tiled','lazy','tail')]
        def once(state,idx,u,key,name,r):
            def piece(lo,hi):
                return project(state,idx[lo:hi],u[lo:hi])
            def batch(start):
                a=[piece(l,l+r) for l in range(start,m,r)]
                return a[0] if len(a)==1 else mx.concatenate(a,axis=0)
            if name in ('dense','tiled'):
                a=np.asarray(batch(0))
            else:
                a=np.asarray(piece(0,r))
                if np.min(key[:r]/a[:,1])>=key[r]/TOTAL:
                    b=batch(r) if name=='lazy' else piece(r,m)
                    a=np.concatenate([a,np.asarray(b)],axis=0)
            k=np.argmin(key[:len(a)]/a[:,1])
            return a,int(k)
        for rep in range(-3,reps):
            doc=rep%3
            key=np.sort(rng.exponential(size=m))
            if rep==-3:key[:]=1.
            if rep==-2:key[0]=0.
            idx=mx.array(rng.permutation(act[doc]))
            u=mx.array(rng.integers(TOTAL,size=m,dtype='i'))
            mx.eval(idx,u)
            done={}
            order=jobs.copy();ordering.shuffle(order)
            for name,r in order:
                t=time.perf_counter_ns()
                a,k=once(ht[doc],idx,u,key,name,r)
                ms=(time.perf_counter_ns()-t)*1.e-6
                assert len(a) in [m,r] and 0<=k<len(a)
                assert (1<=a[:,1]).all() and (a[:,1]<=TOTAL).all()
                done[name,r]=(a,k,ms)
            if rep<0:continue
            for name,r in order:
                a,k,ms=done[name,r]
                b,j,_=done['dense',m]
                if name=='lazy':
                    z,l,_=done['tiled',r]
                    assert k==l and (a==z[:len(a)]).all()
                bad=np.any(a!=b[:len(a)],axis=1).sum()
                out.writerow([half,m,doc,rep,name,r,'%.7f'%ms,len(a),int(len(a)>r and name in ('lazy','tail')),k,int(a[k,0]),int(a[k,1]),int(k!=j or a[k,0]!=b[j,0]),int(a[k,1]!=b[j,1]),int(bad)])
            sys.stdout.flush()
if __name__=='__main__':benchmark(int(sys.argv[1]),int(sys.argv[2]))
