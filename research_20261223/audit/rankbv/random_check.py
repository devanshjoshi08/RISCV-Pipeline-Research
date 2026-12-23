from probe import *
import json,sys
rng=random.Random(579012)
def samplelaw(a,T):
 z=rng.choices(range(a),k=T)
 return tuple(z.count(j)for j in range(a))
def check(a,T,n,k,cases):
 events=Counter()
 for ix in range(cases):
  q={x:samplelaw(a,T) for j in range(n) for x in product(range(a),repeat=j)}
  p={x:samplelaw(a,T) for j in range(n) for x in product(range(a),repeat=j)}
  result=brute(q.__getitem__,p.__getitem__,n,k,True)
  if result[0]:
   print('witness',a,T,n,k,ix,result,flush=True)
   base=f'witness_{a}_{T}_{n}_{k}'
   with open(base+'.json','w')as f: json.dump([(x,q[x],p[x])for x in q],f)
   return
  events.update(result[2])
 print('clean',a,T,n,k,cases,events,flush=True)
for dims in [(2,3,4,4,300),(2,4,5,4,100),(3,3,4,4,500),(3,4,4,4,500),(3,5,4,4,100),(2,3,6,4,100),(3,3,6,4,100),(2,5,5,5,50)]:check(*dims)
