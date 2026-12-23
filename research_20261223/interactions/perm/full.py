"""Direct TLC K=1, batch observed vs speculative dispatch and exact fallback."""
import sys,os,time,hashlib,csv,random
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'order'))
from mdlm import Denoiser,mx,np,BOS,MASK,Tokenizer,work
from tickets import TOTAL
assert os.environ['MLX_ENABLE_TF32']=='0'

def build(model,T,width,method):
    def decide(ids,key,tickets,h):
        active=ids==MASK
        priority=mx.where(active,key,1.e26)
        ranks=mx.argsort(priority).astype(mx.int32)
        d=ranks[:width]
        z=model.scores(h[d])
        def token(row):
            c=mx.cumsum(mx.softmax(row*1.25,axis=-1,precise=True),axis=-1)
            u=tickets[d,None]*(c[:,-1:]/TOTAL)
            return mx.minimum(mx.sum(c<=u,axis=-1),MASK-1).astype(mx.int32)
        v=token(z)
        if method=='lse':
            a=mx.take_along_axis(z,v[:,None],axis=-1)[:,0]
            p=mx.exp(a-mx.logsumexp(z,axis=-1))
        else:
            probs=mx.softmax(z,axis=-1,precise=True)
            p=mx.take_along_axis(probs,v[:,None],axis=-1)[:,0]
        weight=mx.clip(mx.round(p*TOTAL),1.,float(TOTAL)).astype(mx.int32)
        clock=priority[d]/weight.astype(mx.float32)
        r=mx.argmin(clock)
        ok=(clock[r] < priority[ranks[width]]/TOTAL).astype(mx.int32)
        updated=mx.where(mx.arange(T)==d[r],v[r],ids)
        trace=mx.stack([ok,d[r],v[r],weight[r]])
        return updated,trace
    @mx.compile
    def step(ids,key,tickets):return decide(ids,key,tickets,model(ids[None,:])[0])
    @mx.compile
    def keep(ids,key,tickets):
        h=model(ids[None,:])[0]
        result,trace=decide(ids,key,tickets,h)
        return result,trace,h
    return step,keep,mx.compile(decide)
def inputs(T,lane,seed,txt,tok):
    n=T//4
    rows=np.full(T,MASK,dtype='i');rows[0]=BOS
    rows[1:n]=tok.encode(txt[lane],add_special_tokens=False).ids[:n-1]
    rng=np.random.default_rng(seed+lane*17117+T)
    key=rng.exponential(size=(T-n,T)).astype('f')
    u=rng.integers(TOTAL,size=(T-n,T),dtype='i')
    rows=mx.array(rows);ks=[mx.array(v) for v in key];us=[mx.array(v) for v in u]
    mx.eval(rows,ks,us)
    return rows,ks,us
def size(m):return ((m+15)//16)*16
def run(model_steps,data,mode,b):
    x,ks,us=data
    T=len(ks);t=0;calls=projected=bad=batches=0
    start=time.perf_counter_ns()
    log=[]
    while t<T:
        batch=min(b,T-t)
        # A full scan on the step immediately following a failed certificate.
        states=[x];events=[];cache=[]
        for i in range(batch):
            m=T-t-i
            if mode=='dense':width=size(m)
            elif mode=='adaptive':width=32 if m>64 else 16
            else:width=16
            if mode=='keep':
                y,event,h=model_steps[width][1](states[-1],ks[t+i],us[t+i])
                cache.append(h)
            else:
                y,event=model_steps[width][0](states[-1],ks[t+i],us[t+i])
            states.append(y);events.append(event)
            projected+=width;calls+=1
        batchlog=mx.stack(events)
        mx.eval(states[1:],batchlog,cache)
        batchlog=np.asarray(batchlog);batches+=1
        failed=np.flatnonzero(batchlog[:,0]==0)
        if len(failed):
            assert mode!='dense'
            j=int(failed[0]);log.extend(batchlog[:j])
            t+=j;bad+=1
            width=size(T-t)
            if mode=='keep':
                x,event=model_steps[width][2](states[j],ks[t],us[t],cache[j])
            else:
                x,event=model_steps[width][0](states[j],ks[t],us[t])
                calls+=1
            mx.eval(x,event);event=np.asarray(event)
            assert event[0]==1
            t+=1;projected+=width;batches+=1
            log.append(event)
        else:
            x=states[-1];log.extend(batchlog);t+=batch
    final=np.array(x);end=time.perf_counter_ns()
    assert not (final==MASK).any()
    log=np.stack(log);assert log.shape==(T,4) and (log[:,0]==1).all()
    digest=lambda v:hashlib.sha256(v.tobytes()).hexdigest()
    repeat=len({tuple(final[j:j+4]) for j in range(len(final)-T,len(final)-3)})/(T-3)
    return [(end-start)/1.e6,calls,projected,bad,batches,repeat,digest(log),digest(final)],log

def main():
    count=int(sys.argv[1]);seed=int(sys.argv[2]);path=sys.argv[3]
    use_half='--fp32' not in sys.argv
    mx.set_cache_limit(320*1024**2)
    tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    texts=(ROOT/'prose.txt').read_text().splitlines()+(ROOT/'extras.txt').read_text().splitlines()
    model=Denoiser(use_half)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('time,T,lane,seed,path,order,mode,b,ms,calls,rows,misses,syncs,distinct4,tape,out,wrong,pos_wrong,conf_wrong'.split(','))
    arms=[('dense',8),('dense',32),('sparse',1),('sparse',8),('keep',8),('adaptive',8)]
    if '--quick' in sys.argv:arms=[('dense',8),('dense',32),('sparse',1),('sparse',8),('adaptive',8)]
    if '--lite' in sys.argv:arms=[('dense',32),('sparse',1),('sparse',8)]
    for T in [64,128]:
        widths=range(16,3*T//4+1,16)
        links={w:build(model,T,w,path) for w in widths}
        x,k,u=inputs(T,0,seed-1,texts,tok)
        for w in widths:
            for r in (0,1):
                mx.eval(links[w][0](x,k[r],u[r]))
                if any(a[0]=='keep' for a in arms):
                    state,log,h=links[16][1](x,k[r],u[r])
                    mx.eval(state,log,h)
                    mx.eval(links[w][2](x,k[r],u[r],h))
        for lane in range(count):
            data=inputs(T,lane,seed,texts,tok)
            order=arms.copy();random.Random(seed+lane*3137+T).shuffle(order)
            results=[]
            for r,(mode,b) in enumerate(order):
                vals,log=run(links,data,mode,b)
                results.append(([datetime.now(timezone.utc).isoformat(),T,lane,seed,path,r,mode,b,*vals],log))
                if mode=='dense' and b==32:ref=log
            for row,log in results:
                out.writerow([*row,int((log[:,2]!=ref[:,2]).sum()),int((log[:,1]!=ref[:,1]).sum()),int((log[:,3]!=ref[:,3]).sum())])
            sys.stdout.flush()
if __name__=='__main__':main()
