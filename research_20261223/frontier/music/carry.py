from latency import *
LABELS=['waves','old','matched','whole','changes','resamples','cpu_ms']
def carry(pnet,base,start,width,mode,style,seed,n,check=False):
 # The only retained information from the draft path is the distribution
 # table. New independent tickets are consumed in every wave.
 k=width-1
 lib.seed(seed);raw=np.random.default_rng(seed+99971).integers(TICKET,size=(n,k,H),dtype=np.int32)
 y=mx.array(start);mx.eval(y)
 t=16;pc=base
 trials=np.zeros(1,np.int32);fix=np.empty(H,np.int32)
 passes=old=matched=whole=changes=attempts=0
 cost=0.
 r=perf_counter()
 # A point mass on the most recent observed input is the initial guess.
 deck=mx.array(raw)
 q=mx.broadcast_to((mx.arange(V)>=y[...,None]).astype(mx.int32)*TICKET,(k,H,V))
 while t<16+n:
  guess=take(q,deck[passes])
  x=mx.concatenate([y,guess])
  p,pc=pnet(x,offset(t),pc)
  mx.eval(p,pc,x,q)
  tc=perf_counter()
  ap,aq,ax=np.asarray(p),np.ascontiguousarray(np.asarray(q)),np.asarray(x)[1:]
  left=16+n-t
  depth=min(left-1,1 if style in ('lag','dummy')else k)
  got=lib.sparse(mode,depth,ptr(ap),ptr(ax),ptr(aq),ptr(fix),ptr(trials))
  attempts+=trials[0]
  count=min(k,got+1)if style=='trim'else got+1
  if check:
   assert (np.diff(ap,axis=-1,prepend=0)>=0).all()
   for j in range(depth):
    assert np.all((aq[j]<=raw[passes,j,:,None]).sum(-1)==ax[j])
   for j in range(count):
    zx=mx.concatenate([x[j:j+1],mx.full((1,H),V,dtype=mx.int32)])
    z,base=pnet(zx,offset(t+j),base)
    mx.eval(z,base)
    assert np.array_equal(np.asarray(z)[0],ap[j])
   for u,v in zip(base,pc):
    for z,w in zip(u,v):assert np.array_equal(np.asarray(z)[:,:,:t+count],np.asarray(w)[:,:,:t+count])
  if depth:
   old+=1
   matched+=int(got>0)
   whole+=int(got==depth)
   if got<depth:changes+=np.count_nonzero(fix!=ax[got])
  if count<=got:y=guess[count-1:count]
  else:y=mx.array(fix.copy()[None])
  if style=='lag':q=p[count-1:count]
  else:
   # If all K hit and we also consume a bonus, no aligned stale
   # prediction remains. Seed the next proposal with the bonus law.
   first=min(count,k)
   rest=p[first:]
   q=mx.concatenate([rest,mx.broadcast_to(p[-1:],(k-rest.shape[0],H,V))])if rest.shape[0]<k else rest
  t+=count;passes+=1;cost+=perf_counter()-tc
 mx.eval(y)
 return (perf_counter()-r)*1e3,passes,old,matched,whole,changes,attempts,cost*1e3
def main():
 count=int(sys.argv[1]);mx.set_cache_limit(150*1024**2)
 m=Model();pn=kernel(m);a=inputs()
 out=csv.writer(sys.stdout)
 out.writerow(['lane','style','mode','width','n','ms',*LABELS])
 for lane in range(23,24+count):
  raw=a[:,lane]
  x=mx.array(raw);base=padded(m,x[:16])
  orders=[('AR',-1,w)for w in [1,2]]+[('lag',1,2),('dummy',1,3)]
  orders+=[(s,j,w)for s,w in [('trim',3),('full',5)]for j in [4,0,1,2]]
  random.Random(56517+lane).shuffle(orders)
  for s,j,w in orders:
   n=32 if lane>=24 else 10
   seed=239141+481*lane
   if j<0:
    v=rollout2(pn,None,base,None,raw[16:17],0,w,-1,seed,n)
    result=[v[0],n,0,0,0,0,0,0.]
   else:result=carry(pn,base,raw[16:17],w,j,s,seed,n,check=lane==23)
   out.writerow([lane,s,j,w,n,*result]);sys.stdout.flush()
if __name__=='__main__':main()
