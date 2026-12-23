from pathlib import Path
import sys,os,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd()))
from device import *
def digest(values):return hashlib.sha256(values.tobytes()).hexdigest()[:16]
def ar(fn,cache,last,seed,width,step,n=32):
 start=perf_counter();rng=np.random.default_rng(seed)
 p=mx.array(last);deck=mx.array(rng.integers(TICKET,size=(n,H),dtype='i'))
 padding=mx.full((1,H),V,dtype=mx.int32);out=[]
 for j in range(n):
  x=p if width==1 else mx.concatenate([p,padding])
  law,cache=fn(x,offset(j+16),cache)
  p=take(law[:1],deck[j:j+1]);out.append(p)
  if (j+1)%step==0:mx.async_eval(p,cache)
 stream=mx.concatenate(out)
 mx.eval(stream,cache)
 words=np.asarray(stream).copy()
 return (perf_counter()-start)*1e3,words,n,1
def spec(fn,kv,prior,last,seed,tree,style,n=32):
 start=perf_counter();rng=np.random.default_rng(seed)
 random=mx.array(rng.integers(1<<32,size=(n,4,64),dtype='u4'))
 state0=np.zeros(48,'i');state0[1]=3;state0[3]=n
 slots=state0[16:].reshape(4,H)
 draws=rng.integers(TICKET,size=(4,H))
 for h in range(H):slots[:,h]=np.searchsorted(prior[0,h],draws[:,h],side='right')
 prev=mx.array(np.tile(prior,(4,1,1)))
 x=mx.array(np.concatenate([last,slots[:3]]))
 state=mx.array(state0)
 noise=mx.ones((1,),dtype=mx.float32)
 records=mx.full((n+3,H),-1,dtype=mx.int32)
 remaining=n;waves=reads=0
 while remaining:
  for _ in range((remaining+3)//4):
   target,kv=fn(x,state[:1]+16,kv)
   new,nextstate,heads,joint=wave(state,prev,target,random,noise,tree,style)
   records=mx.slice_update(records,joint if tree else heads,state[:1],axes=[0])
   x,state,prev=new,nextstate,target
   waves+=1
   mx.async_eval(x,state,prev,kv,records)
  mx.eval(state);remaining=n-int(np.asarray(state)[0]);reads+=1
  assert remaining>=0 and waves<=n
 mx.eval(records,x,kv)
 words=np.asarray(records)[:n].copy()
 return (perf_counter()-start)*1e3,words,waves,reads
def main():
 mx.set_cache_limit(140*1024**2)
 m=Model();fn=kernel(m);ids=inputs()
 print('lane,name,elapsed_ms,waves,reads,hash',flush=True)
 for lane in [29,22,23,24,25,26,27,28,30]:
  seed=891377+1033*lane
  prefix=mx.array(ids[:16,lane]);cache=padded(m,prefix)
  last=np.ascontiguousarray(ids[16:17,lane])
  h=m.body(m.embed(prefix,0),[None]*L)
  prior=np.asarray(valid_cdf(m.logits(h[-1:]))).copy()
  settings=[('ar1',1,1),('ar2',2,1),('ar1g',1,4),('ar2g',2,4),('ar1all',1,32),('ar2all',2,32),('heads',0,0),('tree',1,0),('fresh',1,2)]
  random.Random(71671+lane).shuffle(settings)
  ref={}
  for name,a,b in settings:
   if name.startswith('ar'):
    elapsed,words,waves,reads=ar(fn,cache,last,seed,a,b)
    if a in ref:assert np.array_equal(ref[a],words)
    ref[a]=words
   else:elapsed,words,waves,reads=spec(fn,cache,prior,last,seed,a,b)
   assert words.shape==(32,H) and words.min()>=0 and words.max()<V
   print(lane,name,elapsed,waves,reads,digest(words),sep=',',flush=True)
if __name__=='__main__':main()
