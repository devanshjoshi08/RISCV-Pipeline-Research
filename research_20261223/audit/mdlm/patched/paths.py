"""Sample the fixed-order target, logging probabilities only at emitted tokens."""
import os,sys,csv
from mdlm import *
texts=[
"The road from the old house to the edge of the forest was a long and narrow one. In the autumn of that year nobody living near the village had seen the sky turn so dark before noon.",
"This report describes the design of an instruction queue for an out of order processor. The first section discusses previous approaches to reducing the energy overhead of associative lookups in the issue stage.",
"There is an easy way to make a pot of soup using the vegetables you have on hand. Start by heating the olive oil in a large pan over medium heat. Add an onion and stir until",
"The difference between the largest and the smallest values was greater than we expected. A second round of measurements taken the following morning showed that the pattern was still present, although the average had fallen.",
"She opened the drawer and took out a little book with a faded yellow cover. The first thing she noticed was a name written in pencil on the first page, and just below the name was",
"The city council has approved plans to extend the local bus service to the new neighborhood. In a statement released on Friday, the mayor said the changes would make it easier to get to the train station.",
"Why do leaves change color in the fall? The answer has to do with the way plants convert light into energy. During the summer, the green color is produced by a substance called chlorophyll that",
"First we split the input into blocks of equal length. Each block contains a header with the number of records and the total size of the payload. To test this approach we ran the code on a small set of data."
]
def setup(tokenizer,lane,n,eps=.01):
    b=16 if n==64 else 32
    prefix=([BOS]+tokenizer.encode(texts[lane]).ids)[:b]
    assert len(prefix)==b,(lane,len(prefix))
    ids=np.array(prefix+[MASK]*(n-b),np.int32)
    seed=np.random.SeedSequence([28709,n,lane])
    a,t,r=map(np.random.default_rng,seed.spawn(3))
    where=a.permutation(np.arange(b,n))
    times=np.exp(-np.cumsum(t.exponential(size=n-b)/np.arange(n-b,0,-1)))
    return ids,where,times,r.random(n-b),int(np.sum(times>=eps))
def paths(n,lanes,d=8):
    assert os.environ['MLX_ENABLE_TF32']=='0'
    mx.set_cache_limit(180*1024*1024)
    model=Denoiser()
    tok=Tokenizer.from_file(str(work/'tokenizer.json'))
    dst=csv.writer(sys.stdout)
    dst.writerow(['n','lane','t','events','time','pos','value','u','p','entropy','peak',*[f'past{j}'for j in range(1,d+1)]])
    for lane in range(lanes):
        ids,where,times,us,total=setup(tok,lane,n)
        rows=[None]*d
        for i in range(total):
            pos=where[i]
            z=model(mx.array(ids[None]))[0]
            seek=np.resize(where[i:i+d+1],d+1).astype(np.int32)
            raw=np.array(model.scores(z[mx.array(seek)]),dtype=float)
            p=np.exp(raw-raw.max(axis=1,keepdims=True));p/=p.sum(1,keepdims=True)
            k=int(np.searchsorted(p[0].cumsum(),us[i]))
            assert ids[pos]==MASK and k<MASK
            old=[r[j+1,k]if r is not None else '' for j,r in enumerate(rows)]
            dst.writerow([n,lane,i,total,times[i],pos,k,us[i],p[0,k],-(p[0]*np.log2(p[0])).sum(),p[0].max(),*old])
            rows=[p,*rows[:-1]];ids[pos]=k
        assert np.sum(ids==MASK)==len(where)-total
        if total<len(where):
            # The terminal fill is a single final target call, no speculative speedup.
            z=model(mx.array(ids[None]))[0];idx=where[total:].astype(np.int32)
            ids[idx]=np.array(mx.argmax(model.scores(z[mx.array(idx)]),axis=1))
            assert np.all(ids!=MASK)
        sys.stdout.flush()
if __name__=='__main__':paths(*[int(k)for k in sys.argv[1:]])
