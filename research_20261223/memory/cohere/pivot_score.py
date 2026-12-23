import sys,csv
from statistics import median as m
from collections import defaultdict
for path in sys.argv[1:]:
 table=defaultdict(dict);sig={};total=slow=0
 for r in csv.DictReader(open(path)):
  n,lay,size,off,t,q=(int(r[x])for x in ('pages','layout','len','offset','trial','mode'))
  assert sig.setdefault((n,size,t),r['check'])==r['check']
  table[n,lay,size,t][q]=(int(r['cpu'])/int(r['lookups']),off)
  total+=int(r['wall'])*1e-9;slow+=int(r['wall'])>1.1*int(r['cpu'])
 print(path,'seconds',round(total,2),'slow',slow)
 for n,lay in sorted({k[:2]for k in table}):
  d=defaultdict(list)
  for (p,l,size,t),r in table.items():
   if (p,l)!=(n,lay):continue
   auto=r[0][0]
   a=[auto/x[0]for _,x in sorted(r.items())]
   alt=1 if r[0][1]==56 else 0
   d['all'].append([*a,a[alt],auto/table[n,2,size,t][0][0]])
   d['split'if r[0][1]==56 else 'rest'].append([*a,a[alt],auto/table[n,2,size,t][0][0]])
  print('pages',n,'layout',lay,'| count median paired baseline over same left right two hint sham shift-split SoA')
  for k,vals in d.items():print(k,len(vals),*(f'{m(x):.3f}' for x in zip(*vals)), 'mean shift',round(sum(v[-2]for v in vals)/len(vals),4))
