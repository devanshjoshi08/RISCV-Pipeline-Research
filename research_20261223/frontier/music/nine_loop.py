from ninecheck import *
from time import perf_counter
import random
def take(cdf,u):return mx.sum(cdf<=u[...,None],axis=-1).astype(mx.int32)
fastpick=mx.fast.metal_kernel(name='ticketPickNine',input_names=['prefix','u'],output_names=['out'],source="""
 uint h=thread_position_in_grid.x;
 uint den=uint(prefix[h*1024+1023]);
 ulong goal=ulong(u[h]+1)*ulong(den)-ulong(den/2);
 uint cutoff=uint((goal+0xfffffful)>>24);
 uint x=0;
 for(uint k=512;k;k>>=1)if(uint(prefix[h*1024+x+k-1])<cutoff)x+=k;
 out[h]=int(x);
""")
def direct_ticket(c,u):
 return fastpick(inputs=[c,u],grid=(H,1,1),threadgroup=(H,1,1),output_shapes=[(1,H)],output_dtypes=[mx.int32])[0]
def verify(a,previous,target,tape,mode,results):
 # Independent Python exact-integer replay of every active rank.
 inp,z,heads,ranks,ys,stats=map(np.asarray,results)
 t,wave=a[0],a[2];n=min(4,a[3]-t)
 q=previous[np.minimum(3,np.arange(4)+a[1])]
 x=a[BASE:RANK].reshape(4,H);r=a[RANK:OUT].reshape(4,H)
 salt=tape[wave,:,:H]>>8
 trigger=n
 for i in range(n):
  qs=np.diff(q[i],axis=-1,prepend=0).tolist()
  ps=np.diff(target[i],axis=-1,prepend=0).tolist()
  if mode:
   y,v=exact9(qs,ps,x[i].tolist(),r[i].tolist(),salt[i].tolist())
   assert (ys[i]==y).all()and v==sum(int(t)<<(32*j)for j,t in enumerate(stats[i,:7]))
  for j in range(H):
   aa=x[i,j];b=r[i,j]
   assert 0<=b<qs[j][aa]
   if b<ps[j][aa]:
    assert heads[i,j]==aa and ranks[i,j]==b
   else:
    src=np.maximum(0,np.asarray(qs[j])-np.asarray(ps[j]))
    dst=np.maximum(0,np.asarray(ps[j])-np.asarray(qs[j])).cumsum()
    rank=(int(src[:aa].sum())+int(b)-ps[j][aa]+int(salt[i,j]))%int(dst[-1])
    bb=np.searchsorted(dst,rank,side='right')
    assert heads[i,j]==bb and ranks[i,j]==qs[j][bb]+rank-(int(dst[bb-1])if bb else 0)
  chosen=ys if mode else heads
  if trigger==n and np.any(chosen[i]!=x[i]):trigger=i
 add=min(trigger+1,n)
 assert z[0]==t+add and z[2]==wave+1 and z[9]==trigger and z[11]==0
 assert np.array_equal(z[OUT+H*t:OUT+H*(t+add)].reshape(-1,H),chosen[:add])
 assert np.array_equal(inp[0],chosen[add-1])
 newx=z[BASE:RANK].reshape(4,H);newr=z[RANK:OUT].reshape(4,H)
 for j in range(min(4,a[3]-z[0])):
  law=target[min(3,j+add)]
  if j<n-add and mode!=2:
   assert np.array_equal(newx[j],heads[j+add])and np.array_equal(newr[j],ranks[j+add])
  else:
   draw=tape[wave,j,16:16+H]>>8
   assert np.array_equal(newx[j],np.sum(law<=draw[:,None],axis=-1))
   assert np.array_equal(newr[j],draw-np.where(newx[j]==0,0,law[np.arange(H),newx[j]-1]))
  if j<3:assert np.array_equal(inp[j+1],newx[j])
def run_ar(fn,kv,last,rng,width,group,n):
 direct=group<0;group=abs(group)
 ts=perf_counter()
 x=mx.array(last)
 tickets=mx.array(rng.integers(TICKET,size=(n,H),dtype='i'))
 blocks=[];pad=mx.full((1,H),BOS,dtype=mx.int32)
 for j in range(n):
  a=x if width==1 else mx.concatenate([x,pad])
  law,kv=fn(a,offset(16+j),kv)
  x=direct_ticket(law,tickets[j])if direct else take(law[:1],tickets[j:j+1]);blocks.append(x)
  if (j+1)%group==0:mx.async_eval(x,kv)
 out=mx.concatenate(blocks)
 mx.eval(out,kv)
 stream=np.asarray(out).copy()
 elapsed=perf_counter()-ts
 return elapsed*1e3,0,1,n,0,0,n,0,0,stream
def play_int(fn,kv,prior,last,seed,mode,group,warm,n=32,check=False):
 rng=np.random.default_rng(seed)
 if mode<0:return run_ar(fn,kv,last,rng,-mode,group,n)
 ref=kv
 ts=perf_counter()
 tape=rng.integers(1<<32,size=(n,4,32),dtype='u4')
 a=np.zeros(OUT+32*H,np.int32);a[1]=3;a[3]=n
 u=rng.integers(TICKET,size=(4,H),dtype='i')
 x=a[BASE:RANK].reshape(4,H)
 x[:]=(prior<=u[...,None]).sum(-1)
 a[RANK:OUT]=(u-np.where(x==0,0,prior[0,np.arange(H),x-1])).reshape(-1)
 old=np.tile(prior,(4,1,1))
 inp=mx.array(np.concatenate([last,x[:3]]))
 table,state,previous=map(mx.array,(tape,a,old))
 setup=(perf_counter()-ts)*1e3
 left=n;calls=0;reads=0
 while left:
  steps=1 if check or group==1 else (left+3)//4
  for j in range(steps):
   target,kv=fn(inp,state[:1]+16,kv)
   answer=advance(state,previous,target,table,mode)
   if check:
    mx.eval(answer,kv,inp,target,previous,state)
    verify(np.asarray(state),np.asarray(previous),np.asarray(target),tape,mode,answer)
    at=int(np.asarray(state)[0]);newat=int(np.asarray(answer[1])[0])
    for col in range(newat-at):
     z=mx.concatenate([inp[col:col+1],mx.full((1,H),BOS,dtype=mx.int32)])
     law,ref=fn(z,offset(16+at+col),ref)
     mx.eval(law,ref)
     assert np.array_equal(np.asarray(law)[0],np.asarray(target)[col])
    for u,v in zip(kv,ref):
     for l,r in zip(u,v):assert np.array_equal(np.asarray(l)[:,:,:newat+warm],np.asarray(r)[:,:,:newat+warm])
   inp,state=answer[:2]
   previous=target;calls+=1
   mx.async_eval(inp,state,previous,kv)
  mx.eval(state);reads+=1
  stat=np.asarray(state)
  left=n-int(stat[0]);assert left>=0 and stat[11]==0 and stat[2]==calls
 mx.eval(inp,kv)
 stream=stat[OUT:OUT+H*n].reshape(n,H).copy()
 elapsed=perf_counter()-ts
 assert stream.min()>=0 and stream.max()<V
 return elapsed*1e3,setup,reads,calls,*stat[[4,5,7,6,12]].tolist(),stream
arms=[('ar1fast',-1,-4),('ar2fast',-2,-4),('ar1',-1,1),('ar1x4',-1,4),('ar2',-2,1),('ar2x4',-2,4),('ar2x32',-2,32),
 ('independent',0,0),('joint',1,0),('joint-sync',1,1),('joint-fresh',2,0)]
def main():
 count=int(sys.argv[1]);start=int(sys.argv[2]);seed=int(sys.argv[3]);top=int(sys.argv[4])
 mx.set_cache_limit(180*1024**2)
 m=Nine()
 regular=m.kernel(lambda y:cdf(y,top))
 direct=m.kernel(lambda y:prefix_law(y[:1],top))
 a=histories(top)
 out=csv.writer(sys.stdout);out.writerow('lane,arm,n,ms,setup,host_reads,waves,corrections,changes,slots,suffix,max_ticks,top'.split(','))
 for j in range(-1,count):
  lane=(start+j)%24
  y,pc,warm,enc=m.init(lane,a[:16,lane])
  prior=cdf(y[-1:],top);mx.eval(prior)
  def fn(ids,pos,kv):return regular(ids,pos+(warm-16),kv,*enc)
  def fastfn(ids,pos,kv):return direct(ids,pos+(warm-16),kv,*enc)
  last=np.ascontiguousarray(a[16:17,lane])
  order=arms.copy();random.Random(seed+311*lane).shuffle(order)
  sample=seed+lane*233
  saved={}
  for name,mode,group in order:
   n=12 if j==-1 else 32
   row=play_int(fastfn if group<0 else fn,pc,np.asarray(prior),last,sample,mode,group,warm,n=n,check=(j==-1))
   if mode in saved:assert np.array_equal(saved[mode],row[-1])
   saved[mode]=row[-1]
   out.writerow([lane,name,n,*row[:-1],top]);sys.stdout.flush()
if __name__=='__main__':main()
