from fractions import Fraction as F
from itertools import product
from collections import Counter
from random import Random
from product_check import add,pair,leaf,binary,random_law
T=F(1);Z=F(0);counts=Counter()
def chain(heads):
 if len(heads)==1:return heads[0]
 return pair(heads[0],chain(heads[1:]))
def scaled(a,p):
 return {x:p*t-a.q.get(x,0) for x,t in a.p.items() if p*t>a.q.get(x,0)}
def lift(a,x,p,cap):
 # Candidate has access to the emitted proposal token and an ordinary
 # maximal coupling's conditional mismatch draw, plus a fixed bound cap.
 q=a.q[x];px=a.p.get(x,Z);D=q-p*px;assert D>0
 if not cap or px>=q:return {}
 gate=cap*(q-px)/D;assert 0<=gate<=1
 out={}
 for y,m in a.K[x].items():
  py=a.p[y];qy=a.q.get(y,Z)
  keep=max(Z,p*py-qy)/(cap*(py-qy))
  assert 0<=keep<=1
  add(out,y,gate*m*keep)
 return out
def cont(aug,x):
 return {y[:-1]:m for y,m in aug.K[x+(0,)].items() if y[-1]==0}
def merge(mass,weights,entry):
 for y,m in weights.items():add(mass,y,entry*m)
def verify(H,K,witness=False):
 # score maps indexed by (number accepted rows,previous draft rows,extra row)
 totals=[{} for _ in range(5)];target={};arrivals={};drafts=0
 def visit(hist,steps,p,q):
  nonlocal drafts
  a=chain(H(hist))
  if len(hist)<K:
   flag=leaf((1,0),(p,1-p))
   aug=pair(a,flag);other=chain([*H(hist),flag])
   E=scaled(a,p);D=sum(E.values())+1-p
   cap=max((e/(a.p[y]-a.q.get(y,0)) for y,e in E.items()),default=Z)
   assert 0<=cap<=p
   assert D==sum(max(Z,v-p*a.p.get(y,Z)) for y,v in a.q.items())
   if not D:counts['unreachable_mismatch']+=1
   if not p:counts['dead_prefix']+=1
   if not E and D:counts['always_stop_on_fallback']+=1
   for x,qx in a.q.items():
    t=min(T,p*a.p.get(x,Z)/qx)
    if t<1:
     c=cont(aug,x);d=cont(other,x);e=lift(a,x,p,p);f=lift(a,x,p,cap)
     assert c==e==f
     assert all(sum(m.values())<=1 for m in (c,d,e,f))
     counts['conditional_different_trees']+=c!=d
     moves=({y:v/D for y,v in E.items()},c,d,e,f)
    else:moves=None
    visit(hist+(x,),steps+[(t,moves)],t,q*qx)
   return
  drafts+=1
  conditional=[{} for _ in totals]
  for method,law in enumerate(conditional):
   remain=1-p
   for y,t in a.p.items():add(law,(K,hist,y),p*t)
   for index in reversed(range(K)):
    if not remain:break
    t,moves=steps[index];assert t<1 and moves is not None
    if method==1:add(arrivals,hist[:index+1],q*remain)
    trans=moves[method]
    for y,m in trans.items():add(law,(index,hist[:index],y),remain*m)
    remain*=1-sum(trans.values())
   assert not remain and sum(law.values())==1
   merge(totals[method],law,q)
  counts['conditional_different_classic']+=conditional[0]!=conditional[1]
  if witness and conditional[0]!=conditional[1]:
   def p_tau(d):return tuple(sum(v for (j,_,_),v in d.items() if j==k) for k in range(K+1))
   print('draft',hist,'BV_tau',p_tau(conditional[0]),'aug_tau',p_tau(conditional[1]))
 visit((),[],T,T)
 assert all(row==totals[0] for row in totals)
 # Independent prefix conservation and complete output distribution tests.
 def full(hist,p,q,rho):
  if hist:assert arrivals.get(hist,Z)==q*(1-rho)
  if len(hist)==K+1:
   if p:target[hist]=p
   return
  a=chain(H(hist))
  for y in a.q.keys()|a.p.keys():
   py=a.p.get(y,Z);qy=a.q.get(y,Z)
   # No mismatch arrival in bonus row, separately traverse to calculate P.
   if len(hist)==K:
    if p and py:target[hist+(y,)]=p*py
   else:full(hist+(y,),p*py,q*qy,min(T,rho*py/qy) if qy else Z)
 full((),T,T,T)
 out={}
 def extend(hist,w):
  if len(hist)==K+1:add(out,hist,w);return
  for x,p in chain(H(hist)).p.items():extend(hist+(x,),w*p)
 for (j,h,y),w in totals[1].items():extend(h+(y,),w)
 assert out==target and sum(out.values())==1
 counts['models']+=1;counts['draft_paths']+=drafts;counts['emitted_support']+=len(totals[0])
def scenario():
 # Row 1 has Q(0)=1 and P(0)=1/2. On its only draft p=1/2.
 root=leaf((1,0,0),(1,1,0));second=leaf((1,1,2),(1,3,0))
 def h(prefix):return [root] if not prefix else [second]
 verify(h,2,True)
def exhaustive():
 pool=binary((1,2))
 for m,l,r in product(pool,repeat=3):
  def h(prefix):
   if not prefix:return [m]
   return [l if prefix[-1]==(0,) else r]
  verify(h,2)
def randomcases():
 for batch,k,num in [(1,4,45),(2,3,60),(3,2,45),(4,1,20)]:
  for i in range(num):
   rng=Random(29071+batch*10117+i);store={}
   def h(prefix):
    if prefix not in store:
     store[prefix]=[leaf(random_law(2,rng),random_law(2,rng)) for _ in range(batch)]
    return store[prefix]
   verify(h,k)
if __name__=='__main__':
 scenario();exhaustive();randomcases()
 for k,v in sorted(counts.items()):print(k,v)
