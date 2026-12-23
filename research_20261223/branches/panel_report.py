from pathlib import Path
from collections import defaultdict,Counter
from glob import glob
from budget_report import modes
import csv,statistics as st
root=Path(__file__).resolve().parent
def file_rows(label,remove):
 out=defaultdict(dict)
 for p in sorted(root.glob(f'budget-{label}-{remove}-*.csv')):
   ds=p.stem.split('-')[-1]
   for r in csv.DictReader(open(p)):
     key=ds,r.pop('trace')
     assert int(r.pop('seed'))==-1
     mode=modes[int(r.pop('mode'))]
     assert mode not in out[key]
     out[key][mode]=Counter({n:int(v) for n,v in r.items()})
 return out
def cases(label):
 a=file_rows(label,0);b=file_rows(label,2)
 sizes={}
 for ds in {d for d,n in a}:
    if ds.startswith('cbp') or ds=='spec':continue
    for r in csv.DictReader(open(root.parent/'frontend'/(ds+'_census.csv'))):sizes[ds,r['name']]=int(r['instructions'])
 out={}
 for key in sorted(a):
   ds,n=key
   count=2400000 if ds.startswith('cbp') else 3000000 if ds=='spec' else sizes[key]
   f=a[key];r=b.get(key,{})
   if not all(m in f for m in ('base','d50','anonAny','rawBank','large')):continue
   base=f['base']['miss']
   v=Counter(pilot=int(label=='P'),ref=base,total=f['base']['total'],roi=count-count//3)
   for m in ('d50','anonAny','rawBank','large'):v[m]=base-f[m]['miss']
   if 'large' in r:
     assert f['base']['total']==r['base']['total']
     v['removed']=base-r['base']['miss']
     v['compact']=base-r['large']['miss']
     v['repair']=v['compact']-v['removed']
     v['compact_anon']=v['compact']-v['anonAny']
   out[key]=v
 return out
def display(desc,cases):
 z=sum((v['ref']for v in cases.values()),0);roi=sum(v['roi'] for v in cases.values())
 print('%16s n%2d base %7d'%(desc,len(cases),z),end='')
 for name in ['d50','rawBank','anonAny','large','removed','compact','compact_anon']:
    if any(name not in v for v in cases.values()):break
    total=sum(v[name] for v in cases.values())
    print(' %s %+5d'%(name,total),end='')
 if all('compact' in v for v in cases.values()):
    wins=sum(v['compact']>0 for v in cases.values());losses=sum(v['compact']<0 for v in cases.values())
    print(' +%d/-%d ΔMPKI %.4f median %.4f'%(wins,losses,1000*sum(v['compact'] for v in cases.values())/roi,st.median(1000*v['compact']/v['roi'] for v in cases.values())),end='')
 print()
if __name__=='__main__':
 p=cases('P');x=cases('X');assert not(set(p)&set(x))
 c={**p,**x}
 display('P',p);display('X',x);display('all',c)
 for ds in sorted({a for a,b in c}):display(ds,{k:v for k,v in c.items() if k[0]==ds})
 if len(c)==72 and all('compact' in v for v in c.values()):
  with (root/'panel.csv').open('w') as f:
    print('dataset,case,'+','.join(next(iter(c.values())).keys()),file=f)
    for (ds,n),v in c.items():print(ds,n,*v.values(),sep=',',file=f)
