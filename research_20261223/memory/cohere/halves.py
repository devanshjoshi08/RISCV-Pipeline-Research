import sys,csv
from collections import defaultdict
from statistics import median as m
for name in sys.argv[1:]:
 rows=defaultdict(list);sec=bad=0
 for r in csv.DictReader(open(name)):
  k=tuple(int(r[x])for x in ('off','marker','kind','read'))
  rows[k].append(int(r['ns'])/int(r['items']))
  sec+=int(r['ns'])*1e-9;bad+=min(int(r['cpu1']),int(r['cpu2']))<.90*int(r['ns'])
 print(name,'seconds',round(sec,2),'pause',bad)
 print('off mark mask |',*(f'{x:4d}'for x in sorted({k[3]for k in rows})))
 for k in sorted({k[:3]for k in rows}):
  print(*(f'{x:4d}'for x in k),'|',*(f'{m(rows[k+(ld,)]):4.0f}'for ld in sorted({v[3]for v in rows if v[:3]==k})))
