from heap_score import rows,roi
from collections import Counter
def bit_count(events,maxage,update='actual',new='zero'):
 mask=0
 hist=Counter()
 for r in events:
  actual=r['rank']
  if not r['chain']:mask=0
  occ=(mask>>actual)&1
  hist['oracle_bad']+=occ==r['taken']
  known=r['ranknprev'] and r['n']-r['ranknprev']<=maxage
  rank=r['rankaddrprev'] if known else 0
  guess=((mask>>rank)&1)==0
  fire=known or (new=='zero')
  if r['n']>400000:
   hist['n']+=1
   hist['known']+=bool(known)
   hist['trials']+=int(bool(fire))
   hist['fixed']+=int(bool(fire and r['wrong'] and guess==r['taken']))
   hist['broke']+=int(bool(fire and not r['wrong'] and guess!=r['taken']))
   hist['bad']+=int(bool(fire and guess!=r['taken']))
  if update=='actual':mask+=1<<actual
  elif update=='guess':mask+=1<<rank
  elif update=='guard':
    if known:mask+=1<<rank
    elif guess==r['taken']:mask+=1<<rank
    else:mask=0
 return dict(hist)
for age in [1024,4096,1<<32]:
 for u in ['actual','guess']:
  print(age,u,bit_count(rows,age,u))
print('unknown',Counter(r['rank']for r in roi if not r['ranknprev']))
print('unknown wrong',Counter(r['rank']for r in roi if r['wrong']and not r['ranknprev']))
