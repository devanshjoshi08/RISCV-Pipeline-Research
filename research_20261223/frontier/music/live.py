from metal import *
import ctypes as ct
import csv,sys,random
lib=ct.CDLL('work/live.dylib')
lib.sample.argtypes=[ct.c_void_p]*3
lib.sample.restype=None
lib.verify.argtypes=[ct.c_int,ct.c_int]+[ct.c_void_p]*5
lib.verify.restype=ct.c_int
lib.seed.argtypes=[ct.c_int]
lib.seed.restype=None
def ptr(x):
 assert x.flags.c_contiguous
 return x.ctypes.data
def rollout(m,q,b,pre,ar,qc,ids,t,k,mode,seed,n=32):
 # caches include exactly [0,t), ids = input at position t. Deferred
 # catch-up folds consumed bonus precursor into next first draft query.
 p=ar.copy();qcache=qc.copy()if qc else None
 lib.seed(seed)
 out=np.zeros((n+9,H),np.int32)
 x=np.empty((9,H),np.int32);qp=np.empty((8,H,V),'d')
 trials=np.zeros(1,np.int32)
 pos=passes=extra=attempts=proposals=accepted=0
 qtime=ptime=ctime=0.
 pending=None
 y=ids;ytemp=np.empty(H,np.int32)
 t0=perf_counter()
 while pos<n:
  passes+=1
  d=min(k,n-pos-1)if mode>=0 else 0
  if mode<0:
   logits=m.fixed(mx.array(y),t,p,k+1)if k else m.call(mx.array(y),t,p)
   mx.eval(logits,p)
   lib.sample(ptr(np.asarray(logits)),ptr(out[pos]),ptr(qp[0]))
   y=out[pos:pos+1];pos+=1;t+=1;continue
  x[0]=y[0]
  t1=perf_counter()
  for j in range(d):
   a=x[j:j+1]
   if pending is not None:
    assert j==0
    a=np.stack([pending,a[0]]);pending=None;extra+=1
   scores=m.call(mx.array(a),t+j+1-len(a),qcache,q,b)
   mx.eval(scores,qcache)
   lib.sample(ptr(np.asarray(scores)[-1]),ptr(x[j+1]),ptr(qp[j]))
  t2=perf_counter()
  target=m.fixed(mx.array(x[:d+1]),t,p,k+1)
  mx.eval(target,p)
  t3=perf_counter()
  got=lib.verify(mode,d,ptr(np.asarray(target)),ptr(x[1:]),ptr(qp),ptr(ytemp),ptr(trials))
  out[pos:pos+got]=x[1:1+got]
  out[pos+got]=ytemp
  attempts+=trials[0];proposals+=d;accepted+=got
  pos+=got+1;t+=got+1;y=out[pos-1:pos]
  if got<d:
   trim(p,t);trim(qcache,t)
  elif d:pending=x[d].copy()
  t4=perf_counter()
  qtime+=t2-t1;ptime+=t3-t2;ctime+=t4-t3
 elapsed=perf_counter()-t0
 assert pos==n and out[:n].min()>=0 and out[:n].max()<V
 return elapsed*1e3,passes,proposals,accepted,extra,attempts,qtime*1e3,ptime*1e3,ctime*1e3
def fast_ar(m,ar,y,t,n=32,k=0):
 # Different finite sampling law. Include as a production-oriented control.
 cache=ar.copy()
 a=mx.array(y)
 r=perf_counter()
 for i in range(n):
  logits=m.fixed(a,t+i,cache,k+1)if k else m.call(a,t+i,cache)
  a=mx.random.categorical(logits,axis=-1)
  mx.async_eval(a,cache)
 mx.eval(a,cache)
 return (perf_counter()-r)*1e3,n,0,0,0,0,0.,0.,0.
def main():
 count=int(sys.argv[1]);n=int(sys.argv[2])
 assert n<=36
 mx.random.seed(12183)
 mx.set_cache_limit(180*1024**2)
 net=Model();all_ids=inputs()
 out=csv.writer(sys.stdout)
 out.writerow('bits,lane,k,mode,emitted,total_ms,waves,proposed,accepted,catchups,attempts,q_ms,p_ms,cpu_ms'.split(','))
 for b in [6,8]:
  q=net.quant(b)
  for lane in range(-1,count):
   t=16
   a=all_ids[:,lane]
   pre=mx.array(a[:t])
   base=prefill(net,pre)
   draft=prefill(net,pre,q,b)
   rows=[(0,-2),(0,-1),(4,-2),(4,-1)]
   rows+=[(d,m)for d in (2,4,8)for m in (0,1,2)]
   rows+=[(4,3)]
   random.Random(1177+lane+17*b).shuffle(rows)
   for k,mode in rows:
    length=n if lane>=0 else 10
    if mode==-2:result=fast_ar(net,base,a[t:t+1],t,length,k)
    else:result=rollout(net,q,b,pre,base,draft,a[t:t+1],t,k,mode,53341+719*lane,length)
    if lane>=0:out.writerow([b,lane,k,mode,length,*result]);sys.stdout.flush()
  del q
if __name__=='__main__':main()
