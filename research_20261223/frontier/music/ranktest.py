from exact import Node
import numpy as np,ctypes as ct
from bisect import bisect_right
class Large:
 def __init__(self,q,p,salt):
  self.q=q;self.p=p;self.salt=salt
  self.total=sum(q);self.width=1
 def size(self,x):return self.q[x[0]],self.p[x[0]]
 def apply(self,x,u):
  j=x[0];q,p=self.size(x)
  assert 0<=u<q
  if u<p:return x,u,0,0
  excess=[a-b for a,b in zip(self.q,self.p)]
  d=sum(max(0,a)for a in excess)
  t=(sum(max(0,a)for a in excess[:j])+u-p+self.salt)%d
  for k,b in enumerate(excess):
   if b>=0:continue
   if t< -b:return (k,),self.q[k]+t,1,0
   t+=b
  raise AssertionError
def exact(q,p,x,r,salt):
 items=[Large(a,b,s)for a,b,s in zip(q,p,salt)]
 u=0
 for i,item in enumerate(items):u=u*q[i][x[i]]+r[i]
 while len(items)>1:items=[Node(a,b)for a,b in zip(items[::2],items[1::2])]
 return items[0].apply(tuple(x),u)
def case(rng,it):
 T=1<<24;n=2+it%11
 def laws():
  raw=rng.uniform(size=(8,n))**(1+it%6)
  if it%13==0:raw[:,1:]=0
  elif it%13==1:raw[:,:-1]=0
  elif it%13==2:raw[:,::2]=0
  v=raw.cumsum(-1)
  return np.rint(v/v[:,-1:]*T).astype('i')
 q=laws();p=laws()
 if it%9==0:p=q.copy()
 if it%19==0:p[:]=T
 if it%11==0:q[:]=T
 t=rng.integers(T,size=(8,),dtype='u4')
 if it%29==0:t[:]=0
 if it%31==0:t[:]=T-1
 x=(q<=t[:,None]).sum(-1).astype('i')
 r=(t-np.where(x==0,0,q[np.arange(8),x-1])).astype('u4')
 salt=rng.integers(1<<32,size=8,dtype='u4')
 a=np.diff(q,axis=-1,prepend=0).tolist();b=np.diff(p,axis=-1,prepend=0).tolist()
 y,v,l,s=exact(a,b,x.tolist(),r.tolist(),(salt>>8).tolist())
 q=np.pad(q,((0,0),(0,2048-n)),constant_values=T)
 p=np.pad(p,((0,0),(0,2048-n)),constant_values=T)
 return q,p,t,x,r,salt,y,v,l,s
def main():
 lib=ct.CDLL('work/ranktest.dylib')
 lib.ranked.argtypes=[ct.c_void_p]*6
 rng=np.random.default_rng(88679)
 z=np.empty(7,'u4');leaves=splices=high=0
 N=4096
 for it in range(N):
  q,p,t,x,r,salt,y,v,l,s=case(rng,it)
  ticks=lib.ranked(*[a.ctypes.data for a in [p,q,salt,x,r,z]])
  assert ticks>0 and ticks<=57
  actual=sum(int(w)<<(32*i)for i,w in enumerate(z))
  assert np.array_equal(x,y)and v==actual,(it,x,y,v,actual)
  leaves+=l;splices+=s;high=max(high,ticks)
 print('n,leaves,splices,max_ticks')
 print(N,leaves,splices,high,sep=',')
if __name__=='__main__':main()
