from devcheck import *
def play(fn,kv,prior,last,seed,mode,kind,n=32,check=False,synchronous=False):
 if mode<0:
  rng=np.random.default_rng(seed)
  ts=perf_counter()
  p=mx.array(last)
  tickets=mx.array(rng.integers(TICKET,size=(n,H),dtype='i'))
  for i in range(n):
   a=p if mode==-1 else mx.concatenate([p,mx.full((1,H),V,dtype=mx.int32)])
   law,kv=fn(a,offset(16+i),kv)
   p=take(law[:1],tickets[i:i+1]);mx.async_eval(p,kv)
  mx.eval(p,kv)
  return [(perf_counter()-ts)*1e3,0,1,n,0,0,n,0]
 ref=kv
 ts=perf_counter()
 rng=np.random.default_rng(seed)
 # Independent support for each wave's acceptance/partner variables,
 # each new proposal and each absolute-position exponential race.
 tape=rng.integers(1<<32,size=(n,4,64),dtype='u4')
 a=np.zeros(48,np.int32);a[1]=3;a[3]=n
 z=a[16:].reshape(4,H)
 if kind==3:
  noise=(1/rng.exponential(size=(n,H,V))).astype('f')
  z[:]=(np.diff(prior,axis=-1,prepend=0).astype('f')*noise[:4]).argmax(-1)
 else:
  noise=np.ones(1,'f');r=rng.integers(TICKET,size=z.shape)
  for h in range(H):z[:,h]=np.searchsorted(prior[0,h],r[:,h],side='right')
 if mode>=2:
  extra=rng.integers(1<<32,size=(n,4,(288 if mode==2 else 192)),dtype='u4')
  tape=np.concatenate([tape,extra],axis=-1)
 old=np.tile(prior,(4,1,1))
 inp=mx.array(np.concatenate([last,z[:3]]))
 table,expnoise,state,previous=map(mx.array,(tape,noise,a,old))
 setup=(perf_counter()-ts)*1e3
 left=n;checks=0;waves=0
 while left>0:
  steps=1 if check or synchronous else (left+3)//4
  for _ in range(steps):
   target,kv=fn(inp,state[:1]+16,kv)
   computed=wave(state,previous,target,table,expnoise,mode,kind)
   if check:
    mx.eval(computed,kv,previous,state,inp,target)
    old=np.asarray(previous);a=np.asarray(state);p=np.asarray(target)
    assert np.all(np.diff(p,axis=-1,prepend=0)>=0)
    gold=host(a,old,p,tape[waves],noise,mode,kind)
    for u,v in zip(gold,computed):assert np.array_equal(u,np.asarray(v)),(u,np.asarray(v))
    count=gold[1][8]
    for j in range(count):
     x=mx.concatenate([inp[j:j+1],mx.full((1,H),V,dtype=mx.int32)])
     cut,ref=fn(x,offset(16+int(a[0])+j),ref)
     mx.eval(cut,ref)
     assert np.array_equal(np.asarray(cut)[0],p[j])
    upto=16+gold[1][0]
    for u,v in zip(kv,ref):
     for x,y in zip(u,v):assert np.array_equal(np.asarray(x)[:,:,:upto],np.asarray(y)[:,:,:upto])
   inp,state=computed[:2]
   previous=target;waves+=1
   mx.async_eval(inp,state,previous,kv)
  mx.eval(state);checks+=1
  status=np.asarray(state)
  left=n-int(status[0]);assert left>=0 and waves==status[2]and waves<=n
 mx.eval(inp,kv)
 return [(perf_counter()-ts)*1e3,setup,checks,waves,*status[[4,5,7,6]].tolist()]
policies=[
 ('ar1',-1,0,False),('ar2',-2,0,False),
 ('heads-heads',0,0,False),('heads-shared',0,3,False),
 ('tree-fresh',1,2,False),('tree-heads',1,0,False),
 ('tree-shared',1,3,False),('tree-tree',1,1,False),
 ('global-shared',2,3,False),('global-heads',2,0,False),('hier-heads',3,0,False),('hier-shared',3,3,False),
 ('tree-sync',1,0,True)]
def main():
 count=int(sys.argv[1]);start=int(sys.argv[2]);seed=int(sys.argv[3])
 mx.set_cache_limit(140*1024**2)
 m=Model();fn=kernel(m);a=inputs()
 out=csv.writer(sys.stdout);out.writerow('lane,arm,n,ms,setup,host_reads,waves,corrections,changes,slots,suffix'.split(','))
 for j in range(-1,count):
  lane=(start+j)%32
  x=mx.array(a[:16,lane]);pc=padded(m,x)
  h=m.body(m.embed(x,0),[None]*L)
  prior=valid_cdf(m.logits(h[-1:]));mx.eval(prior)
  last=np.ascontiguousarray(a[16:17,lane])
  order=policies.copy()
  random.Random(seed+7793*lane).shuffle(order)
  sample=seed+lane*277
  for name,mode,kind,synchronous in order:
   n=12 if j==-1 else 32
   row=play(fn,pc,np.asarray(prior),last,sample,mode,kind,n=n,check=(j==-1),synchronous=synchronous)
   out.writerow([lane,name,n,*row]);sys.stdout.flush()
if __name__=='__main__':main()
