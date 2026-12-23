from latency import *
import os
TRACE=('waves','regular','regular_misses','regular_changes','proposals','lag_slots','stale','stale_accept','stale_changes','global_proposals','cpu_ms')
# A stale row always starts with a fresh ticket, independent of any
# earlier verification decision, including BV's backward selection.
def run(pnet,qnet,pc,qc,start,k,mode,limit,seed,n=32,verify=False):
 lib.seed(seed)
 draws=np.random.default_rng(seed+19139371).integers(TICKET,size=(n,8,H),dtype=np.int32)
 y=mx.array(start)
 mx.eval(y)
 trials=np.zeros(1,np.int32);fix=np.empty(H,np.int32)
 t=16;passes=regular=stale=regular_misses=lag_slots=stale_accept=stale_changes=regular_changes=attempts=proposals=0
 ctime=0.
 queue=[];retry=0;old=None
 check=pc
 t0=perf_counter()
 deck=mx.array(draws)
 while t<16+n:
  left=16+n-t
  reuse=retry>0 and left>1
  d=min(left-1,1 if reuse else k)
  seq=[y];cuts=[]
  if reuse:
   stale+=1
   assert old is not None
   seq.append(take(old,deck[passes,:1]))
   cuts.append(old)
  else:
   regular+=1
   proposals+=d
   for j in range(d):
    a=seq[-1]
    if queue:
     assert j==0
     lag_slots+=len(queue)
     a=mx.concatenate([*queue,a])
     queue=[]
    cut,qc=qnet(a,offset(t+j+1-a.shape[0]),qc)
    seq.append(take(cut,deck[passes,j:j+1]))
    cuts.append(cut);mx.async_eval(seq[-1],cut,qc)
  # Width2 and width5 share target reduction on this shape and backend.
  width=2 if reuse or not d else 5
  if d+1<width:seq.append(mx.full((width-d-1,H),V,dtype=mx.int32))
  x=mx.concatenate(seq)
  p,pc=pnet(x,offset(t),pc)
  q=mx.concatenate(cuts)if d else p
  mx.eval(p,q,x,pc,qc)
  t1=perf_counter()
  ap,aq,ax=np.asarray(p),np.asarray(q),np.asarray(x)[1:]
  if verify:
   for j in range(d):
    assert np.all((aq[j]<=draws[passes,j,:,None]).sum(-1)==ax[j])
    assert np.all(np.diff(aq[j],axis=-1,prepend=0)>=0)
  got=lib.sparse(mode,d,ptr(ap),ptr(ax),ptr(aq),ptr(fix),ptr(trials))
  if verify:
   for j in range(got+1):
    cp,check=pnet(mx.concatenate([seq[j],mx.full((1,H),V,dtype=mx.int32)]),offset(t+j),check)
    mx.eval(cp,check)
    assert np.array_equal(np.asarray(cp)[:1],ap[j:j+1])
   for u,v in zip(check,pc):
    for z,w in zip(u,v):assert np.array_equal(np.asarray(z)[:,:,:t+got+1],np.asarray(w)[:,:,:t+got+1])
  attempts+=trials[0]
  if reuse:
   queue.append(y)
   if got:
    stale_accept+=1
    queue.append(seq[1])
   else:stale_changes+=np.count_nonzero(fix!=ax[0])
  elif d:
   if got==d:queue=[seq[d]]
   else:
    regular_misses+=1
    regular_changes+=np.count_nonzero(fix!=ax[got])
  if got<d and retry<limit:
   old=p[got+1:got+2]
   retry=retry+1 if reuse else 1
  else:retry=0;old=None
  passes+=1;t+=got+1;y=mx.array(fix.copy()[None])
  ctime+=perf_counter()-t1
 mx.eval(y);elapsed=(perf_counter()-t0)*1e3
 assert t==16+n and passes==regular+stale
 return elapsed,passes,regular,regular_misses,regular_changes,proposals,lag_slots,stale,stale_accept,stale_changes,attempts,ctime*1e3
def main():
 count=int(sys.argv[1]);k=int(sys.argv[2]);verify=bool(int(sys.argv[3]))
 mx.set_cache_limit(160*1024**2)
 m=Model();pn=kernel(m);a=inputs()
 q=m.quant(6);qn=kernel(m,q,6)
 out=csv.writer(sys.stdout);out.writerow(['lane','k','mode','limit','n','ms',*TRACE])
 for lane in range(15,16+count):
  raw=a[:,lane];x=mx.array(raw)
  pc=padded(m,x[:16]);qc=padded(m,x[:16],q,6)
  if lane==15:
   for w in range(1,7):mx.eval(qn(x[16:16+w],offset(16),qc))
   for w in [1,2,5]:mx.eval(pn(x[16:16+w],offset(16),pc))
   if not verify:continue
  trials=[(m,l)for m in [4,1,2]for l in [0,1,4]]+[(-1,1),(-1,2)]
  if verify:trials=[(m,4)for m in [4,1,2]]
  random.Random(7913+31*lane).shuffle(trials)
  for mode,limit in trials:
   seed=717413+lane*839
   if mode<0:
    v=rollout2(pn,qn,pc,qc,raw[16:17],0,limit,-1,seed)
    result=[v[0],32,32,0,0,0,0,0,0,0,0,0]
   else:
    result=run(pn,qn,pc,qc,raw[16:17],k,mode,limit,seed,verify=verify)
   out.writerow([lane,k,mode,limit,32,*result]);sys.stdout.flush()
if __name__=='__main__':main()
