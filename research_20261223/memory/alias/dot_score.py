"""Same-trial CPU-time ratios, medians per-score CPU ns and best ordered layout."""
import csv,sys,statistics
from collections import defaultdict
modes=['flat','split','common','table','flat_table']
med=statistics.median
def run(fname):
 table=defaultdict(lambda:defaultdict(dict));digests=defaultdict(set)
 faults=interrupts=dur=0
 for row in csv.DictReader(open(fname)):
  k=tuple(int(row[f]) for f in 'batch prefix tail pad count'.split())
  table[k][int(row['order']),int(row['trial'])][row['mode']]=int(row['cpu'])/int(row['visits'])
  digests[k].add(row['check'])
  faults+=int(row['minflt'])+int(row['majflt']);interrupts+=int(row['wall'])>1.1*int(row['cpu']);dur+=int(row['wall'])
 print(fname,'sec',round(dur*1e-9,3),'faults',faults,'slow',interrupts)
 for k,r in table.items():
  assert len(digests[k])==1
  print(*k,'flat split common table flatT (ns) S/C T/C F/C')
  best={m:(1e9,-1) for m in modes}
  for order in sorted({o for o,t in r}):
   a=[vals for (o,t),vals in r.items() if o==order]
   v={m:med(row[m] for row in a) for m in modes}
   for m in modes:best[m]=min(best[m],(v[m],order))
   ratios=[med(row[left]/row[right]for row in a)for left,right in [('split','common'),('flat_table','table'),('flat','common')]]
   print(order,*(f'{x:.2f}'for x in [*v.values(),*ratios]))
  print('best',*(f'{x:.2f}@{o}'for x,o in best.values()),'F/C',round(best['flat'][0]/best['common'][0],3))
for path in sys.argv[1:]:run(path)
