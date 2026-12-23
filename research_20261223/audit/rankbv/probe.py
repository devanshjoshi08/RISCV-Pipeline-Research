"""Integer block folding, one uniform ticket tape and arbitrary autoregressive targets."""
import itertools,collections,math,random,functools
from collections import Counter
from itertools import product
@functools.lru_cache(None)
def mapping(q,p):
 a=[(x,u) for x in range(len(q)) for u in range(p[x],q[x])]
 b=[(y,v) for y in range(len(p)) for v in range(q[y],p[y])]
 assert len(a)==len(b)
 return dict(zip(a,b))
def sample(q,t):
 for x,n in enumerate(q):
  if t<n:return (q,x,t)
  t-=n
 raise ValueError
def step(rows,p):
 M=N=1;R=0;history=[]
 for (q,x,u),target in zip(rows,p):
  assert 0<=u<q[x] and sum(q)==sum(target)
  history.append((M,N));R+=u*M;M*=q[x];N=min(M,N*target[x])
 xseq=tuple(x for q,x,u in rows)
 if R<N:return xseq,[],True
 left=[]
 for i in reversed(range(len(rows))):
  assert N<=R<M
  M,N=history[i];q,x,_=rows[i];target=p[i]
  u,r=divmod(R,M)
  assert u<q[x]
  y,v=mapping(q,target).get((x,u),(x,u))
  D=v*M+r-N*target[y]
  if D<0:return xseq[:i]+(y,),left[::-1],False
  assert M>N
  rank,rest=divmod(D,M-N)
  assert rank<target[y]
  left.append((target,y,rank));R=N+rest
 raise AssertionError
def run(qfun,pfun,n,k,deck,record=False):
 out=();rows=[];trace=[]
 while len(out)<n:
  while len(rows)<min(n-len(out),k):
   before=out+tuple(x for _,x,_ in rows)
   rows.append(sample(qfun(before),deck[len(before)]))
  xx=tuple(x for _,x,_ in rows)
  p=[pfun(out+xx[:i]) for i in range(len(rows))]
  dx,left,full=step(rows,p)
  if record:trace.append((out,rows,p,dx,left,full))
  out+=dx;rows=left
 return out,trace
def brute(qfun,pfun,n,k,show=False):
 T=sum(pfun(()));counts=Counter();hist=Counter()
 for deck in product(range(T),repeat=n):
  y,tr=run(qfun,pfun,n,k,deck,show);counts[y]+=1
  if show:hist[len(tr)]+=1
 err=0;diff=[]
 for y in product(range(len(pfun(()))),repeat=n):
  wanted=math.prod(pfun(y[:i])[y[i]]for i in range(n))
  if counts[y]!=wanted:diff.append((y,counts[y],wanted));err+=abs(counts[y]-wanted)
 return err/(2*T**n),diff,hist
if __name__=='__main__':
 q0=(4,0,0,0);q1=(1,2,1,0)
 def q(x):return q1 if len(x)==1 else q0
 def target(v=1):
  def p(x):
   if not x:return (2,2,0,0)
   if len(x)==1:return (0,0,0,4) if x[0]==0 else (2,0,0,2)
   if len(x)==2:
    if x[0]==0:return tuple(4*int(k==x[1]) for k in range(4))
    return (0,v,4-v,0)
   return q0
  return p
 for n,k in [(3,3),(4,3),(4,4)]:
  for i in range(5):print(n,k,i,brute(q,target(i),n,k,True))
