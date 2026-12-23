from compiled import *
from live import ptr
import ctypes as ct
sweep=ct.CDLL('work/shift.dylib')
sweep.begin_shift.argtypes=[ct.c_int]*7+[ct.c_void_p]*3
sweep.begin_shift.restype=None
sweep.advance_shift.argtypes=[ct.c_void_p]*2
sweep.advance_shift.restype=ct.c_int
sweep.status_shift.argtypes=[ct.c_void_p]
sweep.status_shift.restype=None
arms=[
 ('ar1',-1,0,0,0),('ar2',-2,0,0,0),
 ('global-shared',2,3,0,0),('heads-heads',0,0,0,0),
 ('tree-fresh',1,4,0,0),('tree-heads',1,0,0,0),('tree-shared',1,3,0,0),
 ('tree-tree',1,1,0,0),('hier-heads',1,0,1,0),('hier-shared',1,3,1,0),
 ('assign-heads',1,0,2,0),('assign-shared',1,3,2,0),('assign-both',1,0,2,1),
 ('greedy-heads',1,0,3,0),('greedy-both',1,0,3,1)]
def run(fn,pc,prev,initial,arm,seed,width,n,check):
 _,verify,refresh,geom,revise=arm
 if verify<0:
  x=mx.array(initial)
  draws=mx.array(np.random.default_rng(seed).integers(TICKET,size=(n,H),dtype=np.int32))
  mx.eval(x,draws)
  r=perf_counter()
  for i in range(n):
   a=x if verify==-1 else mx.concatenate([x,mx.full((1,H),V,dtype=mx.int32)])
   cut,pc=fn(a,offset(16+i),pc)
   x=take(cut[:1],draws[i:i+1]);mx.async_eval(x,pc)
  mx.eval(x,pc)
  return [(perf_counter()-r)*1e3,0,0,n,n,0,0,0,0,0,0,0]
 inp=np.empty((width,H),np.int32)
 extra=np.empty(9,np.int64)
 at=0;cpu=0;ref=pc
 t0=perf_counter()
 sweep.begin_shift(seed,width,verify,refresh,geom,revise,n,ptr(prev),ptr(initial),ptr(inp))
 setup=(perf_counter()-t0)*1e3
 while at<n:
  old=mx.array(inp.copy())
  target,pc=fn(old,offset(16+at),pc)
  mx.eval(target,pc)
  r=perf_counter()
  data=np.asarray(target)
  count=sweep.advance_shift(ptr(data),ptr(inp))
  cpu+=perf_counter()-r
  assert 1<=count<=min(width,n-at)
  if check:
   assert np.all(np.diff(data,axis=-1,prepend=0)>=0)
   for j in range(count):
    y=mx.concatenate([old[j:j+1],mx.full((1,H),V,dtype=mx.int32)])
    cmp,ref=fn(y,offset(16+at+j),ref)
    mx.eval(cmp,ref)
    assert np.array_equal(np.asarray(cmp)[0],data[j])
   for u,v in zip(ref,pc):
    for a,b in zip(u,v):assert np.array_equal(np.asarray(a)[:,:,:16+at+count],np.asarray(b)[:,:,:16+at+count])
  at+=count
 wall=(perf_counter()-t0)*1e3
 sweep.status_shift(ptr(extra))
 return [wall,setup,cpu*1e3,*extra]
def main():
 count=int(sys.argv[1]);width=int(sys.argv[2]);seed=int(sys.argv[3])
 mx.set_cache_limit(160*1024**2)
 m=Model();fn=kernel(m);a=inputs()
 out=csv.writer(sys.stdout)
 out.writerow('lane,width,policy,n,ms,setup,cpu,waves,slots,corrections,changed,suffix,moved,edits,trials,leaves'.split(','))
 for lane in range(-1,count):
  x=mx.array(a[:16,lane])
  pc=padded(m,x)
  h=m.body(m.embed(x,0),[None]*L)
  prev=valid_cdf(m.logits(h[-1:]));mx.eval(prev)
  initial=np.ascontiguousarray(a[16:17,lane])
  order=arms.copy();random.Random(68137*lane+seed).shuffle(order)
  for arm in order:
   n=32 if lane>=0 else 12
   z=run(fn,pc,np.asarray(prev),initial,arm,seed+641*lane,width,n,lane<0)
   out.writerow([lane,width,arm[0],n,*z]);sys.stdout.flush()
if __name__=='__main__':main()
