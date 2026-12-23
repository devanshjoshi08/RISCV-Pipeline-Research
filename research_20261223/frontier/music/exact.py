"""Exhaustive finite ranked-ticket checker for maximal tree couplings."""
from itertools import product
from collections import Counter
from functools import lru_cache
from random import Random
class Leaf:
 def __init__(self,q,p):
  assert sum(q)==sum(p) and len(q)==len(p) and sum(q)>0
  self.q=q;self.p=p;self.total=sum(q);self.width=1
  self.src=[];self.dst=[]
  for i,(a,b)in enumerate(zip(q,p)):
   self.src.extend([((i,),j)for j in range(b,a)])
   self.dst.extend([((i,),j)for j in range(a,b)])
  self.move=dict(zip(self.src,self.dst));assert len(self.src)==len(self.dst)
 def domain(self):return [(i,)for i in range(len(self.q))]
 def size(self,x):return self.q[x[0]],self.p[x[0]]
 def reverse(self):return Leaf(self.p,self.q)
 def apply(self,x,u):
  assert 0<=u<self.q[x[0]]
  if u<self.p[x[0]]:return x,u,0,0
  y,v=self.move[x,u]
  return y,v,1,0
class Node:
 def __init__(self,a,b):
  self.a=a;self.b=b;self.total=a.total*b.total;self.width=a.width+b.width
 def reverse(self):return Node(self.a.reverse(),self.b.reverse())
 def domain(self):return [x+y for x in self.a.domain()for y in self.b.domain()]
 def parts(self,x):return x[:self.a.width],x[self.a.width:]
 def size(self,x):
  a,b=self.parts(x)
  u,v=self.a.size(a);r,s=self.b.size(b)
  return u*r,v*s
 def blocks(self,x,side):
  a,b=self.parts(x);l=self.a.size(a);r=self.b.size(b)
  u,v=min(l),min(r)
  # All common, left residual only, right residual only, both residual.
  return [(0,0,u,v),(u,0,l[side]-u,v),(0,v,u,r[side]-v),(u,v,l[side]-u,r[side]-v)]
 def decode(self,x,u):
  for i,j,m,n in self.blocks(x,0):
   if u<m*n:return i+u//n,j+u%n
   u-=m*n
  raise AssertionError()
 def encode(self,x,a,b):
  t=0
  for i,j,m,n in self.blocks(x,1):
   if i<=a<i+m and j<=b<j+n:return t+(a-i)*n+b-j
   t+=m*n
  raise AssertionError()
 def product(self,x,u):
  a,b=self.parts(x)
  v,w=self.decode(x,u)
  y,s,ca,sa=self.a.apply(a,v);z,t,cb,sb=self.b.apply(b,w)
  return y+z,self.encode(y+z,s,t),ca+cb,sa+sb
 def apply(self,x,u):
  q,p=self.size(x);assert 0<=u<q
  if u<p:return x,u,0,0
  y,v,c1,s1=self.product(x,u)
  qy,py=self.size(y);assert v<py and y!=x
  if v>=qy:return y,v,c1,s1
  a,b=self.parts(y);l=self.a.size(a);r=self.b.size(b)
  assert (l[0]-l[1])*(r[0]-r[1])<0
  assert v>=min(l)*min(r)
  z,w,c2,s2=self.product(y,v)
  a,b=self.parts(z)
  assert all(q<p for q,p in (self.a.size(a),self.b.size(b)))
  assert w>=self.size(z)[0] and w<self.size(z)[1] and z!=x
  return z,w,c1+c2,s1+s2+1
def make(leaves,balance):
 if len(leaves)==1:return Leaf(*leaves[0])
 j=len(leaves)//2 if balance else 1
 return Node(make(leaves[:j],balance),make(leaves[j:],balance))
def check(n):
 back=n.reverse();counts=Counter();out=set();changes=splices=0
 for x in n.domain():
  q,p=n.size(x)
  for u in range(q):
   y,v,k,s=n.apply(x,u)
   assert (x==y)==(u<p)and 0<=v<n.size(y)[1]
   assert k==sum(a!=b for a,b in zip(x,y))and k<=n.width
   assert back.apply(y,v)[:2]==(x,u)
   counts[x,y]+=1;out.add((y,v))
   changes+=k;splices+=s
 assert len(out)==n.total
 for x in n.domain():assert counts[x,x]==min(n.size(x))
 if isinstance(n,Node):
  for lo,hi,child in [(0,n.a.width,n.a),(n.a.width,n.width,n.b)]:
   marginal=Counter()
   for (x,y),k in counts.items():marginal[x[lo:hi],y[lo:hi]]+=k
   sub,_,_=check(child)
   assert marginal==Counter({key:v*(n.total//child.total)for key,v in sub.items()})
 return counts,changes,splices
def main():
 rng=Random(71711);m=tickets=changes=splices=0
 for width,cap,cases in [(2,3,0),(3,2,0),(4,4,100),(5,3,50),(8,2,20)]:
  def sample():
   a=[0]*3
   for _ in range(cap):a[rng.randrange(len(a))]+=1
   return a
  if cases:tests=[[(sample(),sample())for i in range(width)]for _ in range(cases)]
  else:tests=product([((i,cap-i),(j,cap-j))for i in range(cap+1)for j in range(cap+1)],repeat=width)
  for z in tests:
   for balance in ([True,False]if width>=4 else [True]):
    n=make(z,balance);c,a,b=check(n);m+=1;tickets+=n.total;changes+=a;splices+=b
 print('models,tickets,changed_leaves,splices')
 print(m,tickets,changes,splices,sep=',')
if __name__=='__main__':main()
