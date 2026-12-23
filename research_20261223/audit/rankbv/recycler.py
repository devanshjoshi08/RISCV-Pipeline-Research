"""Integer transport for an entire deferred rank, including the inherited lower residue."""
from bern import *
from functools import lru_cache

def transfer(rows,p):
 # Conditional on the input LABELS only. After an interval refresh the lower
 # rejected rank is exactly uniform independent of these labels and the output.
 M=N=1;info=[]
 for (q,x),P in zip(rows,p):
  info.append((M,N));M*=q[x];N=min(M,N*P[x])
 xx=tuple(x for q,x in rows)
 if N:yield xx,(),F(N,M)
 def back(i,left,mass):
  m,n=info[i];q,x=rows[i];P=p[i]
  limit=m*q[x]-min(m*q[x],n*P[x]);assert limit>0
  dest=Counter();emit=Counter()
  for u in range(q[x]):
   y,v=mapping(q,P).get((x,u),(x,u))
   leftbound=max(0,n*P[x]-u*m)
   if leftbound>=m:continue
   cut=min(m,max(leftbound,n*P[y]-v*m))
   emit[y]+=cut-leftbound
   dest[y]+=m-cut
  assert sum(dest.values())+sum(emit.values())==limit
  for y,w in emit.items():
   if w:yield xx[:i]+(y,),left,mass*w/limit
  for y,w in dest.items():
   if w:
    assert n<m and i>0
    yield from back(i-1,((P,y),)+left,mass*w/limit)
 if M>N:yield from back(len(rows)-1,(),F(M-N,M))
def install():
 # Reuse only the dynamic driver. All verification probabilities are independent formulas.
 import inspect
 text=inspect.getsource(bernoulli).replace('def bernoulli(','def integer_wave(').replace(' in integrate(rows,',' in transfer(rows,').replace(' in integrate(r,',' in transfer(r,')
 assert ' in transfer(r,' in text
 exec(text,globals())
install()
def binary_q(x):return (1,2) if x else (0,3)
def binary_p(x):return (1,2) if x in [(1,),(0,1)] else (3,0) if x==(1,1,0) else (2,1)
def extended_suite():
 from stress import suite
 yield binary_q,binary_p,5,5,False
 for n in [5,6]:
  q,p=matrix(f'target_{n}.json')
  yield q,p,n,n,False
 yield from suite()
if __name__=='__main__':
 import inspect
 src=inspect.getsource(result).replace('def result(','def keep_prefix(').replace('nextstate[out+emit,tuple(carried)', '''if scheme=='amb-last':
    jmax=max((j for j,(_,_,u) in enumerate(carried) if u is None),default=-1)
    carried=[(P,y,None if j<=jmax and P[y]>1 else d)for j,(P,y,d)in enumerate(carried)]
    cost=sum(d is None for P,y,d in carried)
   nextstate[out+emit,tuple(carried)''')
 exec(src,globals())
 count=different=0;changes=Counter();cost=Counter();bad=Counter()
 for i,(q,p,n,k,rep) in enumerate(extended_suite()):
  avg=integer_wave(q,p,n,k,rep)
  reference=bernoulli(q,p,n,k,rep)
  different+=avg!=reference;count+=1
  for scheme in ['all','all-last','amb-last','prefix']:
   out=keep_prefix(q,p,n,k,'amb-last',rep) if scheme=='prefix' else result(q,p,n,k,scheme,rep)
   tv,steps,draws,error=out
   bad[scheme]+=tv!=0
   cost[scheme]+=draws
   changes[scheme]+=avg!=steps
   if i==0:print('simple',scheme,tv,steps,draws,avg,reference,flush=True)
 print('problems',count,'NFE differs from Bernoulli',different)
 for scheme in bad:print(scheme,'wrong',bad[scheme],'NFE differs from whole',changes[scheme],'draws',float(cost[scheme]/count))
