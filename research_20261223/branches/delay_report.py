from collections import Counter,defaultdict
import csv,sys
from pathlib import Path
def report(ds):
 src=Path(f'tiles-C1-{ds}.csv')
 reference={r['name']:int(r['misses']) for r in csv.DictReader(src.open()) if r['mode']=='cross' and r['closed']=='0'}
 totals=defaultdict(Counter);detail=defaultdict(Counter)
 for r in csv.DictReader(open(f'delay-{ds}.csv')):
  n,d=map(r.pop,['name','delay'])
  s=Counter({k:int(v) for k,v in r.items()})
  s['base']=reference[n];s['net']=s['base']-s['miss'];s['pos']=s['net']>0;s['neg']=s['net']<0
  totals[d].update(s);detail[d][n]=s['net']
 for d,c in totals.items():
  print(ds,d,'net',c['net'],'/',c['base'],round(100*c['net']/c['base'],2),'same',c['same_miss'],'@',c['pos'],c['neg'],'top',detail[d].most_common(3),'worst',detail[d].most_common()[-2:])
if __name__=='__main__':
 for ds in sys.argv[1:]:report(ds)
