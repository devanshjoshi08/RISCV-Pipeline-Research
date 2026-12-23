from statistics import median as m
import sys,csv
from collections import defaultdict
for path in sys.argv[1:]:
 d=defaultdict(lambda:defaultdict(dict));check={};total=bad=0
 for r in csv.DictReader(open(path)):
  n,h,t,q=(int(r[x])for x in ('pages','layout','trial','mode'))
  assert check.setdefault((n,t),r['check'])==r['check']
  d[n,h][t][q]=int(r['cpu'])/int(r['lookups'])
  total+=int(r['wall'])*1e-9;bad+=int(r['wall'])>int(r['cpu'])*1.1
 print(path,'sec',round(total,2),'slow',bad)
 print('n layout | auto pair separate endhint sham highonly midhint | pair/endhint pair/separate pair/mid pair/SoA-auto')
 for (n,h),table in sorted(d.items()):
  def ratio(ll,rhs,hh=h):
   ar=[table[t][ll]/d[n,hh][t][rhs]for t in table]
   return f'{m(ar):.3f}({sum(x>1 for x in ar)}/{len(ar)})'
  print(n,h,'|',*(f'{m(x[k]for x in table.values()):.1f}'for k in range(7)),'|',ratio(1,3),ratio(1,2),ratio(1,6),ratio(1,0,2))
