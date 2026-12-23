from live import *
lib.tickets.argtypes=lib.verify.argtypes
lib.tickets.restype=ct.c_int
TICKET=1<<24
WIDTH=9
def distribution(logits):
 # Stored CDF is the operational law, shared by AR and by verification.
 cp=mx.cummax(mx.cumsum(mx.softmax(logits,axis=-1),axis=-1),axis=-1)
 cut=mx.minimum(mx.round(cp*TICKET),TICKET).astype(mx.int32)
 return mx.concatenate([cut[...,:-1],mx.full((*cut.shape[:-1],1),TICKET,dtype=mx.int32)],axis=-1)
def take(cut,r):
 return mx.sum(cut<=r[...,None],axis=-1).astype(mx.int32)
def advance(m,q,b,ar,qc,ids,t,k,mode,seed,n=32):
 p=ar.copy();qcache=qc.copy()
 lib.seed(seed)
 randoms=np.random.default_rng(seed+741851).integers(TICKET,size=(n,8,H),dtype=np.int32)
 trials=np.zeros(1,np.int32);fix=np.empty(H,np.int32)
 pos=passes=extra=attempts=proposals=accepted=0
 ctime=0.;pending=None
 y=mx.array(ids)
 mx.eval(y)
 t0=perf_counter()
 deck=mx.array(randoms)
 if mode<0:
  for j in range(n):
   logits=m.fixed(y,t+j,p,WIDTH)if k else m.call(y,t+j,p)
   y=take(distribution(logits),deck[j,:1])
   mx.async_eval(y,p)
  mx.eval(y,p)
  return (perf_counter()-t0)*1e3,n,0,0,0,0,0.
 while pos<n:
  d=min(k,n-pos-1)
  draws=[y];cutoffs=[]
  for j in range(d):
   a=draws[-1]
   if pending is not None:
    assert j==0
    a=mx.concatenate([pending,a],axis=0)
    pending=None;extra+=1
   scores=m.call(a,t+j+1-a.shape[0],qcache,q,b)
   cut=distribution(scores[-1:]);cutoffs.append(cut)
   draws.append(take(cut,deck[passes,j:j+1]))
   mx.async_eval(draws[-1],cut,qcache)
  inp=mx.concatenate(draws)
  pc=distribution(m.fixed(inp,t,p,WIDTH))
  qc=mx.concatenate(cutoffs)if d else pc
  mx.eval(pc,qc,inp,p,qcache)
  tc=perf_counter()
  # Keep host arrays live until the C interface has returned.
  ap,aq,ax=np.asarray(pc),np.asarray(qc),np.asarray(inp)[1:]
  got=lib.tickets(mode,d,ptr(ap),ptr(ax),ptr(aq),ptr(fix),ptr(trials))
  attempts+=trials[0];proposals+=d;accepted+=got
  passes+=1;pos+=got+1;t+=got+1;y=mx.array(fix.copy()[None])
  if got<d:
   trim(p,t);trim(qcache,t)
  elif d:pending=draws[d]
  ctime+=perf_counter()-tc
 mx.eval(y)
 elapsed=perf_counter()-t0
 assert pos==n
 return elapsed*1e3,passes,proposals,accepted,extra,attempts,ctime*1e3
def check(m,a):
 out=csv.writer(open('tickets_check.csv','w'))
 out.writerow(['lane','start','n','values','mismatch','p_distance_mean','p_distance_max'])
 for lane in range(4):
  x=mx.array(a[:,lane])
  t=16+lane
  base=prefill(m,x[:t])
  ar=base.copy()
  scores=mx.concatenate([m.fixed(x[t+i:t+i+1],t+i,ar,WIDTH)for i in range(WIDTH)])
  ref=distribution(scores)
  mx.eval(ref)
  p=np.asarray(scores).astype('d')
  p=np.exp(p-p.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True)
  ap=np.asarray(ref)
  measured=np.diff(ap,axis=-1,prepend=0)/TICKET
  tv=np.abs(measured-p).sum(-1)/2
  for n in [1,2,3,5,9]:
   g=distribution(m.fixed(x[t:t+n],t,base.copy(),WIDTH))
   mx.eval(g)
   match=np.count_nonzero(np.asarray(g)!=ap[:n])
   out.writerow([lane,t,n,n*H*V,match,tv[:n].mean(),tv[:n].max()])
   assert match==0
  r=mx.array(np.random.default_rng(13).integers(TICKET,size=(WIDTH,H),dtype=np.int32))
  ids=np.asarray(take(ref,r))
  assert np.all(ids==np.sum(ap<=np.asarray(r)[...,None],axis=-1))
def main2():
 count=int(sys.argv[1]);n=int(sys.argv[2])
 assert n<=36
 mx.set_cache_limit(200*1024**2)
 net=Model();all_ids=inputs()
 check(net,all_ids)
 out=csv.writer(sys.stdout)
 out.writerow('bits,lane,k,mode,emitted,total_ms,waves,proposed,accepted,catchups,attempts,cpu_ms'.split(','))
 for b in [6,8]:
  q=net.quant(b)
  for lane in range(-1,count):
   t=16
   a=all_ids[:,lane]
   pre=mx.array(a[:t])
   base=prefill(net,pre)
   draft=prefill(net,pre,q,b)
   rows=[(0,-2),(WIDTH-1,-2)]
   rows+=[(d,m)for d in (2,4,8)for m in (0,1,2)]
   rows+=[(4,3)]
   random.Random(7191+lane+17*b).shuffle(rows)
   for k,mode in rows:
    length=n if lane>=0 else 11
    result=advance(net,q,b,base,draft,a[t:t+1],t,k,mode,853341+719*lane,length)
    if lane>=0:out.writerow([b,lane,k,mode,length,*result]);sys.stdout.flush()
  del q
if __name__=='__main__':main2()
