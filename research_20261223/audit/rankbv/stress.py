from reset import *
import sys
rng=random.Random(61371)
def randomlaws(T,a,n):
 def samplelaw():
  z=rng.choices(range(a),k=T)
  return tuple(z.count(i)for i in range(a))
 return {x:samplelaw() for j in range(n) for x in product(range(a),repeat=j)}
def suite():
 for i in range(4):
  yield fair,markov,4+i,4,bool(i%2)
 for a,T,n,k,trials in [(2,2,5,4,64),(2,3,4,4,64),(3,3,4,4,24),(2,3,5,4,25),(2,4,5,4,10),(3,3,5,3,10),(2,3,6,4,6),(2,4,6,5,3)]:
  for r in range(trials):
   q=randomlaws(T,a,n);p=randomlaws(T,a,n)
   yield q.__getitem__,p.__getitem__,n,k,bool(r%2)
if __name__=='__main__':
 methods=['carry','changed','all','up-last','amb-last','amb-two','amb-end2']
 failed=Counter();nfe=Counter();cost=Counter();first={}
 for i,(q,p,n,k,re) in enumerate(suite()):
  for kind in methods:
   tv,steps,r,diff=result(q,p,n,k,kind,re)
   failed[kind]+=tv>0;cost[kind]+=r;nfe[kind]+=steps
   if tv and kind not in first:first[kind]=(i,n,k,re,str(tv))
  if i%25==0:print(i+1,'bad',dict(failed),flush=True)
 print('num',i+1)
 for m in methods:print(m,'bad',failed[m],'nfe',round(float(nfe[m]/(i+1)),6),'rank_resets',round(float(cost[m]/(i+1)),6),'first',first.get(m))
