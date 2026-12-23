import csv,sys
from collections import Counter,defaultdict
def report(path):
 rows=defaultdict(Counter)
 for r in csv.DictReader(open(path)):
  g=int(r['category']);tr=r['trace']
  rows[tr,g].update({k:int(x) for k,x in r.items() if k not in ('category','trace')})
 cats={g for tr,g in rows}
 for g in sorted(cats):
  print(g,dict(sum((v for (tr,cat),v in rows.items() if cat==g),Counter())))
 a={tr:sum((rows[tr,k]for k in (0,1,2)),Counter())for tr,g in rows}
 print('top <=16B trace load split both isolated lower_miss iso_lower_miss')
 for tr,v in sorted(a.items(),key=lambda it:-it[1]['isolated'])[:12]:
  print(tr,*(v[k]for k in ('loads','split','both','isolated','lower_miss','iso_lower_miss')))
for p in sys.argv[1:]:report(p)
