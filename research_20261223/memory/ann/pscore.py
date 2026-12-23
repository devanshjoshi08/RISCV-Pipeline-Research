import sys,csv
from collections import Counter,defaultdict
for name in sys.argv[1:]:
 d=defaultdict(Counter)
 for r in csv.DictReader(open(name)):
   k=tuple(int(r[f])for f in ('ef','order','bits'))
   d[k].update({f:int(x)for f,x in r.items()})
 print(name,'ef order bits | percent of full lines first group deferred terminal | group→deferred delta')
 for k,c in sorted(d.items()):
   print(*k,'|',*(f'{100*c[f]/c["full"]:.2f}'for f in ('first','group','deferred','terminal')),'|',round(100*(1-c['deferred']/c['group']),2))
