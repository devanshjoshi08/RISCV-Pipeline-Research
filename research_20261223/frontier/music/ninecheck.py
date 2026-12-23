from parler import *
from ranktest import Large,Node
def exact9(q,p,x,r,salt):
 nodes=[None]*9+[Large(a,b,t)for a,b,t in zip(q,p,salt)]
 for i in range(8,0,-1):nodes[i]=Node(nodes[2*i],nodes[2*i+1])
 perm=[7,8,0,1,2,3,4,5,6]
 u=0
 for j in perm:u=u*q[j][x[j]]+r[j]
 y,z,_,_=nodes[1].apply(tuple(x[i]for i in perm),u)
 return list(y[2:]+y[:2]),z
def check_random(n=200):
 rng=np.random.default_rng(37912);max_ticks=0
 for rep in range(n):
  def law():
   v=rng.random((4,H,V))
   v[...,10:]=0
   if rep%5==0:v[...,1:]=0
   c=(v**4).cumsum(-1)
   return np.rint(c/c[...,-1:]*TICKET).astype('i')
  p,q=law(),law()
  deck=rng.integers(1<<32,size=(8,4,32),dtype='u4')
  t=rng.integers(TICKET,size=(4,H),dtype='i')
  a=np.zeros(OUT+H*32,np.int32);a[3]=8
  x=a[BASE:RANK].reshape(4,H);x[:]=np.sum(q<=t[...,None],axis=-1)
  r=a[RANK:OUT].reshape(4,H)
  for i in range(4):r[i]=t[i]-np.where(x[i]==0,0,q[i,np.arange(H),x[i]-1])
  result=advance(*map(mx.array,(a,q,p,deck)),1)
  mx.eval(result)
  inp,b,heads,ranks,ys,stats=map(np.asarray,result)
  assert b[11]==0
  for j in range(4):
   y,z=exact9(np.diff(q[j,:,:10],axis=-1,prepend=0).tolist(),np.diff(p[j,:,:10],axis=-1,prepend=0).tolist(),x[j].tolist(),r[j].tolist(),(deck[0,j,:H]>>8).tolist())
   assert np.array_equal(ys[j],y) and z==sum(int(t)<<(32*i)for i,t in enumerate(stats[j,:7]))
   max_ticks=max(max_ticks,int(stats[j,7]))
 print('cases,max_ticks');print(n*4,max_ticks,sep=',')
if __name__=='__main__':check_random()
