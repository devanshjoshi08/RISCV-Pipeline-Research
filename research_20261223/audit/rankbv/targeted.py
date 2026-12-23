from stress import *
from latent import check
for n,T in [(5,3),(6,3)]:
 for i in range(200):
  q=randomlaws(T,2,n);p=randomlaws(T,2,n)
  q[()]=(0,3);p[()]=(2,1)
  q[(1,)]=p[(1,)]=(1,2)
  q[(1,1)]=(1,2);p[(1,1)]=(2,1)
  p[(1,1,0)]=(3,0);p[(1,1,1)]=(0,3)
  a,b=q.__getitem__,p.__getitem__
  tv,steps,d,errors=result(a,b,n,n,'up-last')
  if tv:
   print('bad',n,i,tv,errors[:3],flush=True)
   with open(f'target_{n}.json','w') as f:json.dump([(x,q[x],p[x])for x in q],f)
   for policy in ['amb-last','all','all-last','amb-end2']:
    print(policy,result(a,b,n,n,policy)[:3],flush=True)
   break
 else:print('clean',n,flush=True)
