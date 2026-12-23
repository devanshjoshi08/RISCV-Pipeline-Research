from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from collections import defaultdict,Counter
import random
from product_check import add,leaf,pair,binary,ternary,random_law
stats=Counter()
def verify(root,count=True):
 a,b=root.children
 # Independent derivation of one proposal step from observable child joint couplings.
 def condition(node):
  co=defaultdict(dict)
  for (x,y),p in node.J.items():co[x][y]=p/node.q[x]
  return co
 ca,cb=condition(a),condition(b)
 # Raw MRC fixed point; remove only exact self loops. Each nonself
 # transition moves a child from a deficit to a surplus permanently.
 @lru_cache(None)
 def absorption(x):
  dist={};self_loop=F(0);calls=F(1)
  l,r=x[:a.size],x[a.size:]
  for u,pa in ca[l].items():
   for v,pb in cb[r].items():
    y=u+v;t=pa*pb;py=root.p.get(y,0);qy=root.q.get(y,0)
    assert py>0
    stop=max(0,1-qy/py)
    add(dist,y,t*stop)
    repeat=t*(1-stop)
    if not repeat:continue
    if x==y:self_loop+=repeat;continue
    suffix,cost=absorption(y);calls+=repeat*cost
    for z,m in suffix.items():add(dist,z,repeat*m)
  assert self_loop<1 and sum(dist.values())==1-self_loop
  return {y:p/(1-self_loop) for y,p in dist.items()},calls/(1-self_loop)
 # Lazy algorithm using at-least-one rejection conditioning.
 def lazy(x):
  l,r=x[:a.size],x[a.size:]
  ra=a.p.get(l,0)/a.q[l];rb=b.p.get(r,0)/b.q[r]
  if ra>=1:return {l+z:p for z,p in b.K[r].items()}
  if rb>=1:return {z+r:p for z,p in a.K[l].items()}
  d=1-ra*rb
  first=[(1-ra)*rb/d,ra*(1-rb)/d,(1-ra)*(1-rb)/d]
  assert sum(first)==1
  def settle(child,y,ratio):
   assert ratio>0
   inv=child.q.get(y,0)/child.p[y]
   return max(0,1-inv/ratio)/(1-inv)
  out={}
  if first[0]:
   for u,pa in a.K[l].items():
    t=settle(a,u,rb)
    add(out,u+r,pa*first[0]*t)
    if t<1:
     for v,pb in b.K[r].items():add(out,u+v,pa*pb*first[0]*(1-t))
  if first[1]:
   for v,pb in b.K[r].items():
    t=settle(b,v,ra)
    add(out,l+v,pb*first[1]*t)
    if t<1:
     for u,pa in a.K[l].items():add(out,u+v,pa*pb*first[1]*(1-t))
  for u,pa in a.K[l].items():
   for v,pb in b.K[r].items():add(out,u+v,pa*pb*first[2])
  return out
 expected=F(0);rejected=F(0);worst=F(0)
 for x,kernel in root.K.items():
  output,cost=absorption(x)
  assert kernel==output==lazy(x)
  rejection=root.q[x]-root.p.get(x,0)
  expected+=rejection*cost;rejected+=rejection;worst=max(cost,worst)
  if count:stats['rejected_support_points']+=1
 assert expected<=1
 if count:stats['roots']+=1
 return rejected,expected,worst,expected/rejected if rejected else 0
if __name__=='__main__':
 for pool in (binary((1,2,3,4)),ternary(2)):
  for a,b in product(pool,repeat=2):verify(pair(a,b))
 rng=random.Random(531)
 for _ in range(256):
  nodes=[leaf(random_law(d,rng),random_law(d,rng)) for d in [rng.choice((2,3)) for k in range(rng.choice((3,4,5)))]]
  while len(nodes)>1:
   k=rng.randrange(len(nodes)-1)
   nodes[k:k+2]=[pair(*nodes[k:k+2])]
  verify(nodes[0])
 print(dict(stats))
 print('delta reject expected unconditional-max-input rejected-mean')
 for k in [2,4,8,12,20,32]:
  eps=F(1,2**k);a=leaf((1,1),(F(1,2)-eps,F(1,2)+eps))
  vals=verify(pair(a,a),False)
  print('2^-'+str(k),*[format(float(x),'.10g') for x in vals])
