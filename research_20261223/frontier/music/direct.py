"""Simultaneously maximal product and leaves, without internal subgroups."""
from exact import Leaf,product,Counter,Random
from math import prod
class Star:
 def __init__(self,laws):
  self.leaf=[Leaf(q,p)for q,p in laws]
  self.width=len(laws)
  self.total=prod(l.total for l in self.leaf)
 def domain(self):
  return product(*[range(len(l.q))for l in self.leaf])
 def reverse(self):
  return Star([(l.p,l.q)for l in self.leaf])
 def size(self,x):
  return prod(l.q[i]for l,i in zip(self.leaf,x)),prod(l.p[i]for l,i in zip(self.leaf,x))
 def chart(self,x,side):
  a=1;out=[]
  for l,i in zip(self.leaf,x):
   q,p=l.q[i],l.p[i]
   s=(q,p)[side];out.append((a,s,min(q,p)));a*=s
  return out
 def pack(self,x,r,side):
  rank=0
  for (a,s,c),d in zip(self.chart(x,side),r):
   assert 0<=d<s
   rank=rank*c+d if d<c else a*c+rank*(s-c)+d-c
  return rank
 def unpack(self,x,z,side):
  r=[]
  for a,s,c in reversed(self.chart(x,side)):
   if z<a*c:z,u=divmod(z,c)
   else:z,u=divmod(z-a*c,s-c);u+=c
   r.append(u)
  assert z==0
  return tuple(reversed(r))
 def independent(self,x,r):
  a=[l.apply((i,),u)for l,i,u in zip(self.leaf,x,r)]
  return tuple(v[0][0]for v in a),tuple(v[1]for v in a)
 def forward(self,x,rank):
  # Raw product rank supplied within x. Subsequent source ranks can be
  # generated from independent tickets by pack on side zero.
  if rank<self.size(x)[1]:return x,rank,0
  hops=0;changed=set()
  while True:
   hops+=1
   a=self.unpack(x,rank,0)
   y,b=self.independent(x,a)
   delta={j for j,(u,v)in enumerate(zip(x,y))if u!=v}
   assert delta and not delta.intersection(changed)
   changed.update(delta)
   rank=self.pack(y,b,1)
   if rank>=self.size(y)[0]:return y,rank,hops
   x=y
 def check(self):
  back=self.reverse();seen=set();pairs=Counter();maxhop=0;eager=0
  for x in self.domain():
   q,p=self.size(x)
   for u in range(q):
    r=self.unpack(x,u,0)
    assert self.pack(x,r,0)==u
    a,b=self.independent(x,r)
    y,v,d=self.forward(x,u)
    maxhop=max(maxhop,d)
    if a==x or (p==0 and self.size(a)[0]==0):
     eager+=1;assert y==a and v==self.pack(a,b,1)
    assert (x==y)==(u<p)
    assert back.forward(y,v)==(x,u,d)
    assert 0<=v<self.size(y)[1]
    pairs[x,y]+=1;seen.add((y,v))
  assert len(seen)==self.total and maxhop<=self.width
  for x in self.domain():assert pairs[x,x]==min(self.size(x))
  for h,l in enumerate(self.leaf):
   a=Counter()
   for (x,y),cnt in pairs.items():a[x[h],y[h]]+=cnt
   b=Counter()
   for i,z in enumerate(l.q):
    for j in range(z):
     y,t,_,_=l.apply((i,),j)
     b[i,y[0]]+=self.total//l.total
   assert a==b
  return eager,maxhop
def main():
 rng=Random(12481)
 print('heads,laws,tickets,eager,maxhop')
 for h,t,n in [(2,3,0),(3,2,0),(4,2,0),(5,3,60),(8,2,25),(9,2,25)]:
  def single():
   x=[0]*3
   for i in range(t):x[rng.randrange(3)]+=1
   return tuple(x)
  if n:models=([(single(),single())for _ in range(h)]for i in range(n))
  else:models=product([((i,t-i),(j,t-j))for i in range(t+1)for j in range(t+1)],repeat=h)
  tickets=count=maxhop=eager=0
  for laws in models:
   star=Star(laws);e,j=star.check()
   eager+=e;maxhop=max(maxhop,j);tickets+=star.total;count+=1
  print(h,count,tickets,eager,maxhop,sep=',')
if __name__=='__main__':main()
