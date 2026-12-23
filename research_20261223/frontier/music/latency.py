from compiled import *
lib.sparse.argtypes=lib.tickets.argtypes
lib.sparse.restype=ct.c_int
def rollout2(pnet,qnet,pc,qc,start,k,w,mode,seed,n=32):
 lib.seed(seed)
 draws=np.random.default_rng(seed+645811).integers(TICKET,size=(n,8,H),dtype=np.int32)
 y=mx.array(start)
 mx.eval(y)
 pos=passes=extra=attempts=proposals=accepted=0
 ctime=0.;pending=None
 trials=np.zeros(1,np.int32);fix=np.empty(H,np.int32)
 t=16
 t0=perf_counter()
 deck=mx.array(draws)
 if mode<0:
  slots=mx.full((w-1,H),V,dtype=mx.int32)if w>1 else None
  for j in range(n):
   scores,pc=pnet(mx.concatenate([y,slots])if w>1 else y,offset(t+j),pc)
   y=take(scores[:1],deck[j,:1])
   mx.async_eval(y,pc)
  mx.eval(y,pc)
  return (perf_counter()-t0)*1e3,n,0,0,0,0,0.
 while pos<n:
  d=min(k,n-pos-1)
  seq=[y];cuts=[]
  for j in range(d):
   a=seq[-1]
   if pending is not None:
    assert j==0
    a=mx.concatenate([pending,a]);pending=None;extra+=1
   cut,qc=qnet(a,offset(t+j+1-a.shape[0]),qc)
   seq.append(take(cut,deck[passes,j:j+1]))
   cuts.append(cut);mx.async_eval(seq[-1],cut,qc)
  if d+1<w:seq.append(mx.full((w-d-1,H),V,dtype=mx.int32))
  x=mx.concatenate(seq)
  p,pc=pnet(x,offset(t),pc)
  q=mx.concatenate(cuts)if d else p
  mx.eval(p,q,x,pc,qc)
  t1=perf_counter()
  ap,aq,ax=np.asarray(p),np.asarray(q),np.asarray(x)[1:]
  if __import__('os').environ.get('CHECK'):
   for name,u in [('p',ap),('q',aq)]:
    dlt=np.diff(u,axis=-1,prepend=0)
    if dlt.min()<0 or np.any(u[...,-1]!=TICKET):
     bad=np.unravel_index(dlt.argmin(),dlt.shape)
     raise ValueError((mode,t,pos,d,name,bad,u.shape,dlt.min(),u[...,-1].min(),u[...,-1].max(),u[bad[:-1]][max(0,bad[-1]-3):bad[-1]+3]))
   for j in range(d):assert np.all((aq[j]<=draws[passes,j,:,None]).sum(-1)==ax[j])
  got=lib.sparse(mode,d,ptr(ap),ptr(ax),ptr(aq),ptr(fix),ptr(trials))
  attempts+=trials[0];proposals+=d;accepted+=got
  passes+=1;pos+=got+1;t+=got+1;y=mx.array(fix.copy()[None])
  if d and got==d:pending=seq[d]
  ctime+=perf_counter()-t1
 mx.eval(y)
 assert pos==n
 return (perf_counter()-t0)*1e3,passes,proposals,accepted,extra,attempts,ctime*1e3
def compare(pnet,base,a,lane,out):
 # Eight autoregressive queries have the same full prefix as a single pass.
 t=16
 for w in (5,9):
  ref,pc=pnet(a[t:t+w],offset(t),base)
  mx.eval(ref,pc)
  for ar in sorted(set((1,2,w))):
   cache=base;cuts=[]
   for j in range(w):
    z=mx.full((ar-1,H),V,dtype=mx.int32)
    ids=mx.concatenate([a[t+j:t+j+1],z])if ar>1 else a[t+j:t+j+1]
    c,cache=pnet(ids,offset(t+j),cache)
    cuts.append(c[:1])
   c=mx.concatenate(cuts)
   mx.eval(c,cache)
   errors=np.asarray(c)-np.asarray(ref)
   tv=np.abs(np.diff(errors,axis=-1,prepend=0)).sum(-1)/(2*TICKET)
   kv=sum((np.asarray(k)[:,:,:t+w]!=np.asarray(v)[:,:,:t+w]).sum()for p,q in zip(cache,pc)for k,v in zip(p,q))
   out.writerow([lane,w,ar,errors.size,np.count_nonzero(errors),tv.mean(),tv.max(),kv])
   if ar==w:assert not kv and not errors.any()
def main3():
 count=int(sys.argv[1]);mx.set_cache_limit(220*1024**2)
 m=Model();pn=kernel(m);a=inputs()
 log=open('latency_check.csv','w')
 check=csv.writer(log);check.writerow(['lane','batched_width','ar_width','values','mismatch','mean_head_tv','max_head_tv','kv_mismatch'])
 out=csv.writer(sys.stdout)
 out.writerow('bits,lane,k,mode,width,emitted,total_ms,waves,proposed,accepted,catchups,attempts,cpu_ms'.split(','))
 for b in [6,8]:
  q=m.quant(b);qn=kernel(m,q,b)
  for lane in range(7,8+count):
   raw=a[:,lane];x=mx.array(raw)
   pc=padded(m,x[:16]);qc=padded(m,x[:16],q,b)
   if b==6 and lane<11:compare(pn,pc,x,lane,check);log.flush()
   wide=5 if b==6 else 9
   rows=[(0,-2,w)for w in (1,2,wide)]
   rows+=[(2,0,5),(4,0,5),(4,1,5),(4,2,5),(wide-1,3,wide)]
   rows+=[(2,1,5),(2,2,5)]if b==6 else [(8,1,9),(8,2,9)]
   random.Random(8731+lane*79+b).shuffle(rows)
   for k,mode,w in rows:
    n=32 if lane>=8 else 11
    v=rollout2(pn,qn,pc,qc,raw[16:17],k,w,mode,781353+lane*997,n)
    if lane>=8:out.writerow([b,lane,k,mode,w,n,*v]);sys.stdout.flush()
  del qn,q
 log.close()
if __name__=='__main__':main3()
