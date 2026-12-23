from reset import *
def integrate(rows,p):
 z=[F(1)];x=tuple(x for _,x in rows)
 for i,((Q,a),P) in enumerate(zip(rows,p)):
  z.append(min(F(1),z[-1]*P[a]/Q[a]))
 if z[-1]:yield x,(),z[-1]
 def reverse(i,left,mass):
  assert mass>0 and i>=0
  Q,a=rows[i];P=p[i]
  d=Q[a]-z[i]*P[a];assert d>0
  kept=*[(P,a)],*left
  k=max(Q[a]-P[a],0)
  if d>k:yield from reverse(i-1,kept,mass*(d-k)/d)
  destinations=Counter(y for (b,u),(y,v) in mapping(Q,P).items() if b==a)
  assert sum(destinations.values())==k
  for y,num in destinations.items():
   w=mass*num/d
   f=max(z[i]*P[y]-Q[y],F(0))/(P[y]-Q[y])
   if f>0:yield x[:i]+(y,),left,w*f
   if f<1:yield from reverse(i-1,((P,y),)+left,w*(1-f))
 if z[-1]<1:yield from reverse(len(rows)-1,(),1-z[-1])
def bernoulli(q,p,n,k,repeat=False):
 T=sum(q(()))
 @functools.lru_cache(None)
 def solve(out,rows,tail):
  if len(out)==n:return Counter({(out,0):F(1)})
  m=min(n-len(out),k)
  nextstate=Counter()
  def finish(r,pr):
   prior=out+tuple(x for _,x in r)
   if len(r)<m:
    Q=tail if repeat and tail else q(prior)
    for x,v in enumerate(Q):
     if v:finish(r+((Q,x),),pr*v/T)
   else:
    P=[p(prior[:i])for i in range(len(out),len(out)+m)]
    for y,left,weight in integrate(r,P):nextstate[out+y,left,P[-1] if repeat else ()]+=pr*weight
  finish(rows,F(1));assert sum(nextstate.values())==1
  result=Counter()
  for args,mass in nextstate.items():
   for (answer,calls),prob in solve(*args).items():result[answer,calls+1]+=mass*prob
  return result
 dist=solve((),(),());avg=sum(prob*c for (y,c),prob in dist.items())
 marginal=Counter()
 for (y,c),prob in dist.items():marginal[y]+=prob
 for y,v in marginal.items():assert v==F(math.prod(p(y[:i])[y[i]]for i in range(n)),T**n)
 return avg
if __name__=='__main__':
 print('binary witness',bernoulli(fair,markov,4,4))
 def case(x):return (2,0,0) if not x else (1,1,0)
 def tgt(x):
  if not x:return (1,1,0)
  if len(x)==1:return (0,0,2)
  return tuple(2*(x[-1]==j) for j in range(3)) if x[0]==0 else (0,2,0)
 print('three-label example',result(case,tgt,3,3,'all')[:3],bernoulli(case,tgt,3,3))
 def inv(x):
  if len(x)<2:return tgt(x)
  return (2,0,0) if x[0]==1 else tgt(x)
 print('reverse example',result(case,inv,3,3,'all')[:3],bernoulli(case,inv,3,3))
 from stress import suite
 count=diff=0;extreme=[]
 for i,(q,p,n,k,repeat) in enumerate(suite()):
  tv,avg,_,_=result(q,p,n,k,'all',repeat);assert not tv
  ref=bernoulli(q,p,n,k,repeat)
  if ref!=avg:
   diff+=1;extreme.append((float(avg-ref),i,str(avg),str(ref)))
  count+=1
 print('tests',count,'NFE differences',diff,'low',min(extreme,default=None),'high',max(extreme,default=None))
