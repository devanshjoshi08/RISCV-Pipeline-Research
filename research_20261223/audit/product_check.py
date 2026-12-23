from fractions import Fraction as F
from itertools import product
from collections import defaultdict,Counter
import random
stats=Counter()
def add(d,k,v):
 if v:d[k]=d.get(k,0)+v
def law(xs):
 s=sum(xs);return {(i,):F(x,s) for i,x in enumerate(xs) if x}
def cart(a,b):return {x+y:s*t for x,s in a.items() for y,t in b.items()}
def measures(d,projection):
 z={}
 for x,p in d.items():add(z,projection(x),p)
 return z
def compress(d,key):return sum(p for x,p in d.items() if key(x))
def exact_factor(a,x,y,b,l,z):
 qa,pa=a.q[x],a.p.get(x,0);qb,pb=b.q[l],b.p.get(l,0)
 da,db=qa-pa,qb-pb;D=qa*qb-pa*pb
 sa,ta=a.p[y],a.q.get(y,0);sb,tb=b.p[z],b.q.get(z,0)
 assert min(da,db,D,sa-ta,sb-tb)>0
 # Direct rational masses, no divisions by a proposed zero-support atom.
 one=da*max(0,sa*pb-ta*qb)/((sa-ta)*D)
 two=db*max(0,sb*pa-tb*qa)/((sb-tb)*D)
 both=1-one-two
 assert min(one,two)>=0 and both>=da*db/D>0
 # Check the literal ratio rule as a second independent evaluation.
 ra,rb=pa/qa,pb/qb
 literal_a=(rb if not ta else max(0,rb*sa/ta-1)/(sa/ta-1))*(1-ra)/(1-ra*rb)
 literal_b=(ra if not tb else max(0,ra*sb/tb-1)/(sb/tb-1))*(1-rb)/(1-ra*rb)
 assert (one,two)==(literal_a,literal_b)
 u,v,A,B=da/qa,db/qb,1-ta/sa,1-tb/sb
 assert both==(u*(min(1,v/A)-v)+v*min(1,u/B))/(u+(1-u)*v)
 stats['both_options']+=1
 stats['zero_q_surplus']+=int(not ta or not tb)
 stats['zero_p_deficit']+=int(not pa or not pb)
 stats['exact_boundary']+=int(sa*pb==ta*qb or sb*pa==tb*qa)
 stats['positive_all_three']+=int(one>0 and two>0)
 return one,two,both
class Node:
 def __init__(self,q,p,children=None):
  self.q=q;self.p=p;self.children=children;self.size=len(next(iter(q)))
  self.K={};self.J={};deficit=sum(max(0,qx-p.get(x,0)) for x,qx in q.items())
  for x,qx in q.items():
   px=p.get(x,0);add(self.J,(x,x),min(px,qx))
   if px>=qx:continue
   if children is None:K={y:(py-q.get(y,0))/deficit for y,py in p.items() if py>q.get(y,0)}
   else:
    a,b=children;l,r=x[:a.size],x[a.size:];ka=a.K.get(l);kb=b.K.get(r)
    assert ka or kb
    if not ka:K={l+z:m for z,m in kb.items()};stats['right_only_deficit']+=1
    elif not kb:K={y+r:m for y,m in ka.items()};stats['left_only_deficit']+=1
    else:
     K={}
     for y,m in ka.items():
      for z,n in kb.items():
       c,d,e=exact_factor(a,l,y,b,r,z)
       add(K,y+r,m*n*c);add(K,l+z,m*n*d);add(K,y+z,m*n*e)
   assert sum(K.values())==1
   for y,t in K.items():
    assert p.get(y,0)>q.get(y,0) and x!=y and t>0
    add(self.J,(x,y),(qx-px)*t)
   self.K[x]=K
  assert sum(self.J.values())==1
  assert measures(self.J,lambda xy:xy[0])==q
  assert measures(self.J,lambda xy:xy[1])==p
  for x in q.keys()|p.keys():assert self.J.get((x,x),0)==min(q.get(x,0),p.get(x,0))
  if children is not None:
   a,b=children
   assert measures(self.J,lambda t:(t[0][:a.size],t[1][:a.size]))==a.J
   assert measures(self.J,lambda t:(t[0][a.size:],t[1][a.size:]))==b.J
   stats['child_projection_checks']+=2
  stats['nodes']+=1;stats['joint_atoms']+=len(self.J)
def pair(a,b):return Node(cart(a.q,b.q),cart(a.p,b.p),(a,b))
def leaf(q,p):return Node(law(q),law(p))
def binary(totals):
 distributions={F(j,t) for t in totals for j in range(t+1)}
 return [leaf((1-q,q),(1-p,p)) for q,p in product(sorted(distributions),repeat=2)]
def ternary(total):
 v=[p for p in product(range(total+1),repeat=3) if sum(p)==total]
 return [leaf(q,p) for q,p in product(v,repeat=2)]
def enumerate_two(pool):
 for a,b in product(pool,repeat=2):
  pair(a,b);stats['trees_2']+=1
def enumerate_three(pool):
 for a,b,c in product(pool,repeat=3):
  l=pair(pair(a,b),c);r=pair(a,pair(b,c))
  assert l.q==r.q and l.p==r.p
  stats['different_trees']+=l.J!=r.J
  stats['trees_3']+=2
def random_law(n,rng):
 candidates=(0,0,1,1,2,3,7,23,2**55+7)
 while True:
  weights=[rng.choice(candidates) for _ in range(n)]
  if sum(weights):return weights
def random_trials(n):
 rng=random.Random(479221)
 for test in range(n):
  count=3+test%3
  nodes=[leaf(random_law(d,rng),random_law(d,rng)) for d in [rng.choice((2,3)) for _ in range(count)]]
  while len(nodes)>1:
   j=rng.randrange(len(nodes)-1);nodes[j:j+2]=[pair(*nodes[j:j+2])]
  stats['trees_random']+=1
def witnesses():
 a=leaf((1,1),(3,1))
 b=leaf((1,1),(3,1))
 c=leaf((1,1),(3,1))
 root=pair(pair(a,b),c);other=pair(a,pair(b,c))
 # Select topology after conditioning on the first proposal.
 switched={}
 for case,t in enumerate((root,other)):
  for (x,y),p in t.J.items():
   if x[0]==case:add(switched,(x,y),p)
 assert measures(switched,lambda xy:xy[0])==root.q
 out=measures(switched,lambda xy:xy[1])
 print('example Q_i=(1/2,1/2), P_i=(3/4,1/4)')
 print('adaptive_target_difference',[(y,str(out.get(y,0)-m)) for y,m in root.p.items() if out.get(y,0)!=m])
 for indices in [(0,1),(1,2),(0,2)]:
  same=compress(root.J,lambda t:all(t[0][k]==t[1][k] for k in indices))
  p=measures(root.p,lambda y:tuple(y[k] for k in indices));q=measures(root.q,lambda y:tuple(y[k] for k in indices))
  bound=sum(min(q.get(x,0),m) for x,m in p.items())
  print('subset',indices,'same',same,'bound',bound)
 assert out!=root.p
if __name__=='__main__':
 witnesses();enumerate_two(binary((1,2,3,4)));enumerate_two(ternary(2));enumerate_three(binary((1,2)))
 random_trials(360)
 for k,v in sorted(stats.items()):print(k,v)
