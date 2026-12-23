from bench import *
def compiled_chunk(fn):
 @mx.compile
 def step(p,cache,start,deck):
  out=[]
  for j in range(4):
   x=mx.concatenate([p,mx.full((1,H),V,dtype=mx.int32)])
   cut,cache=fn(x,start+j,cache)
   p=take(cut[:1],deck[j:j+1]);out.append(p)
  return p,cache,mx.concatenate(out)
 return step
def unroll(step,cache,last,seed):
 ts=perf_counter()
 rng=np.random.default_rng(seed)
 deck=mx.array(rng.integers(TICKET,size=(32,H),dtype='i'));p=mx.array(last)
 out=[]
 for i in range(0,32,4):
  p,cache,records=step(p,cache,offset(i+16),deck[i:i+4]);out.append(records)
  mx.async_eval(p,cache,records)
 rec=mx.concatenate(out);mx.eval(rec,cache);x=np.asarray(rec).copy()
 return (perf_counter()-ts)*1e3,x,32,1
def trial():
 mx.set_cache_limit(140*1024**2)
 m=Model();fn=kernel(m);step=compiled_chunk(fn);ids=inputs()
 print('lane,name,elapsed_ms,waves,reads,hash',flush=True)
 for lane in [29,22,23,24,25,26,27,28,30]:
  prefix=mx.array(ids[:16,lane]);cache=padded(m,prefix)
  last=np.ascontiguousarray(ids[16:17,lane]);seed=891377+1033*lane
  prior=np.asarray(valid_cdf(m.logits(m.body(m.embed(prefix,0),[None]*L)[-1:]))).copy()
  settings=['ar2','tree','unroll','heads','fresh']
  random.Random(711217+lane).shuffle(settings);seen=[]
  for name in settings:
   if name=='ar2':r=ar(fn,cache,last,seed,2,1)
   elif name=='unroll':r=unroll(step,cache,last,seed)
   else:r=spec(fn,cache,prior,last,seed,int(name!='heads'),2 if name=='fresh' else 0)
   elapsed,words,waves,reads=r
   if name in ['ar2','unroll']:seen.append(words)
   print(lane,name,elapsed,waves,reads,digest(words),sep=',',flush=True)
  assert np.array_equal(*seen)
if __name__=='__main__':trial()
