import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'interactions'/'perm'))
from fused import *
import ast
p=Path(__file__).resolve().parents[1]/'mdlm'/'panel.py'
parts=next(ast.literal_eval(n.args[0]) for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='extend')
texts=[parts[i]+' '+parts[(i+1)%4]+' '+parts[(i+2)%4]for i in range(4)]
def direct(m,N,width):
    # Packed unsorted active IDs. Swap selected position with the last
    # active slot. Inactive padding always points at a committed position.
    slots=mx.arange(3*N//4,dtype=mx.int32)
    complete=mx.arange(N,dtype=mx.int32)
    @mx.compile
    def step(ids,key,tickets,indices,last):
        h=m(ids[None])[0]
        d=indices[:width]
        choices=fused(h[d],m,tickets[d])
        conf=choices[:,1]
        clock=mx.where(ids[d]==MASK,key[d]/conf.astype(mx.float32),1.e26)
        # Match the dense path's key-ordered tie resolution.
        r=mx.argmin(mx.where(clock==mx.min(clock),key[d],1.e26))
        pos=d[r]
        updated=mx.where(complete==pos,choices[r,0],ids)
        trace=mx.stack([mx.array(1,dtype=mx.int32),pos,choices[r,0],conf[r]])
        new=mx.where(slots==last,pos,mx.where(slots==r,indices[last],indices))
        return updated,new,trace
    return step

def fast(fn,data):
    x,keys,tickets=data
    n=len(keys)
    t=time.perf_counter_ns()
    slots=mx.arange(x.shape[0]-n,x.shape[0],dtype=mx.int32)
    steps=[];rows=0
    for j in range(n):
        width=size(n-j);rows+=width
        x,slots,event=fn[width](x,keys[j],tickets[j],slots,mx.array(n-j-1,dtype=mx.int32))
        steps.append(event)
        if (j+1)%8==0:mx.async_eval(x,slots,*steps[-8:])
    hist=mx.stack(steps);mx.eval(hist,x)
    log=np.array(hist);val=np.array(x);end=time.perf_counter_ns()
    assert len(set(log[:,1]))==n and not np.any(val==MASK)
    digest=lambda v:hashlib.sha256(v.tobytes()).hexdigest()
    return [(end-t)/1e6,n,rows,0,1,-1,digest(log),digest(val)],log

def main():
    mx.set_cache_limit(320*1024**2)
    m=Denoiser(True);tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    seed=633711
    out=csv.writer(sys.stdout);out.writerow('T,lane,seed,order,mode,ms,calls,rows,bad,sync,tag,tape,final,wrongpos,wrongtoken,wrongconf,utc'.split(','))
    for N in [512]:
        widths=list(range(16,3*N//4+1,16))
        arms={w:build(m,N,w,'tile')for w in widths}
        fasts={w:direct(m,N,w)for w in widths}
        x,k,u=inputs(N,3,seed-1,[a+' '+a for a in texts],tok)
        indices=mx.arange(N//4,N,dtype=mx.int32)
        for w in widths:
            mx.eval(arms[w][0](x,k[0],u[0]))
            y,g,h=arms[w][1](x,k[1],u[1]);mx.eval(y,g,h)
            mx.eval(arms[w][2](x,k[0],u[0],h))
            mx.eval(fasts[w](x,k[0],u[0],indices,mx.array(w-1,dtype=mx.int32)))
        for lane in [0]:
            order=['fast','guard32'];random.Random(4571*N+831*lane).shuffle(order)
            data=inputs(N,lane,seed,[a+' '+a for a in texts],tok)
            d=[]
            for j,method in enumerate(order):
                ans,z=fast(fasts,data)if method=='fast'else run(arms,data,method,32 if method=='dense'else 1)
                if method=='fast':ref=z
                d.append(([N,lane,seed,j,method,*ans],z,datetime.now(timezone.utc)))
            for desc,z,stamp in d:
                out.writerow([*desc,*np.count_nonzero(z[:,1:]!=ref[:,1:],axis=0),stamp])
            sys.stdout.flush()
            print(N,lane,datetime.now(timezone.utc),file=sys.stderr,flush=True)
if __name__=='__main__':main()
