import csv,statistics as s
from collections import defaultdict,Counter
from pathlib import Path
seeds=(474021,773321,578912,150865)
allrows=[]
for seed in seeds:
 allrows.extend(csv.DictReader(open(f'run{seed}.csv')))
def stable(z):
 return all(z[k+'0']==z[k+'1'] and (int(z[k+'0'])>>12)==1 for k in 'rs')
print('total stable',len(allrows),sum(map(stable,allrows)))
print('groups',Counter(tuple(int(z[k])>>12 for k in ['s0','s1','r0','r1'])for z in allrows))
def score(rows,detail):
 tab=defaultdict(lambda:defaultdict(list))
 for z in rows:
  k=z['pattern'],int(z['steps']);p=tab[k][z['method']]
  p.append(float(z['ns']))
 methods=['plain','wfe','blind','classDSB','sham','prior','fixed','freeze','oracleGrid']
 med={k:{m:s.median(v)for m,v in g.items()}for k,g in tab.items()}
 subset=defaultdict(list)
 for (p,n),g in sorted(med.items()):
  if not all(m in g for m in methods+['class','exp','yield']):continue
  baseline=min(g[k]for k in ('plain','exp','yield','wfe'))
  pairs={'bestBase':baseline,**{k:g[k]for k in methods}}
  if detail:print(p,n,'adaptive_ns',round(g['class'],3),'base',round(baseline,3),'fixed',round(g['fixed'],3),'frozen',round(g['freeze'],3),'grid',round(g['oracleGrid'],3))
  for key,value in pairs.items():
   for label in [p,'all']:subset[label,key].append(value/g['class'])
 for label in (['all','slowblock','fastblock','coin','rare']if detail else ['all']):
  print(label,len(subset[label,'fixed']),{m:round(s.geometric_mean(subset[label,m]),4)for m in ['bestBase']+methods})
score(allrows,True)
for seed in seeds:
 print(seed,end=' ');score([z for z in allrows if int(z['seed'])==seed],False)
print('stable');score([z for z in allrows if stable(z)],False)
