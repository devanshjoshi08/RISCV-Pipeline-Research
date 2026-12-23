from bern import *
def a(x):return (2,0,0) if len(x)!=1 else (1,1,0)
def b(x,id=1):
 if not x:return (1,1,0)
 if len(x)==1:return (0,0,2)
 if len(x)==2:
  i=x[1] if not x[0] else id
  return tuple(2*(k==i)for k in range(3))
 return (2,0,0)
for id in [0,1]:
 p=lambda x:b(x,id)
 print('target after (1,2)',id,'BV Bernoulli',bernoulli(a,p,4,4))
 for m in ['carry','all','up-last','amb-last','amb-end2']:
  tv,steps,r,_=result(a,p,4,4,m)
  print(' ',m,'TV',tv,'NFE',steps,'draws',r)
