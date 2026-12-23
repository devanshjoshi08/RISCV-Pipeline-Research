import random,sys,csv
from time import perf_counter
from mdlm import *
def bench(half,experiments=8):
    mx.set_cache_limit(256*1024*1024)
    m=Denoiser(half)
    rng=np.random.default_rng(88651);sched=random.Random(29411)
    out=csv.writer(sys.stdout)
    out.writerow(['type','half','n','rows','rep','ms','max_delta','mismatch'])
    for n,gear in [(64,[1,2,4,6,8]),(128,[1,2,4,6,8]),(256,[1,2,4,8])]:
        old=rng.integers(0,MASK,size=(max(gear),n),dtype=np.int32)
        old[rng.random(old.shape)<.5]=MASK;old[:,0]=BOS
        vals={k:mx.array(old[:k])for k in gear}
        ref=m(vals[max(gear)])
        mx.eval(ref)
        def execute(k):return m(vals[k])
        jobs=gear*experiments;sched.shuffle(jobs)
        for i,k in enumerate(gear+jobs):
            t=perf_counter();a=execute(k);mx.eval(a)
            ms=(perf_counter()-t)*1e3
            if i<len(gear):continue
            d=np.abs(np.asarray(a).astype(float)-np.asarray(ref[:k]).astype(float))
            out.writerow(['body',int(half),n,k,jobs[:i-len(gear)].count(k),ms,d.max(),np.count_nonzero(d)])
        sys.stdout.flush()
    h=ref.reshape(-1,D)[:256]
    logits=m.project(h);mx.eval(logits)
    gear=[1,2,3,4,5,6,7,8,10,12,16,20,32,42,64,72,128,256]
    vals={k:mx.contiguous(h[:k])for k in gear};mx.eval(vals)
    jobs=gear*experiments;sched.shuffle(jobs)
    for i,k in enumerate(gear+jobs):
        t=perf_counter()
        a=m.project(vals[k]);mx.eval(a)
        ms=(perf_counter()-t)*1e3
        if i<len(gear):continue
        rep=jobs[:i-len(gear)].count(k)
        top=bad=None
        if rep==0:
            d=np.abs(np.asarray(a).astype(float)-np.asarray(logits[:k]).astype(float))
            top=d.max();bad=np.count_nonzero(d)
        out.writerow(['head',int(half),256,k,rep,ms,top,bad])
        sys.stdout.flush()
if __name__=='__main__':bench(bool(int(sys.argv[1])),int(sys.argv[2]))
