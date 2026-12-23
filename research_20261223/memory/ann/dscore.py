import csv,sys
from collections import Counter,defaultdict
for path in sys.argv[1:]:
 d=defaultdict(Counter)
 for row in csv.DictReader(open(path)):
  k=row.pop('label');d[k].update({n:int(x)for n,x in row.items()})
 print(path,'label tails per 1000 within-parent / deferred / exact, normalized residual gap, traffic delta vs baseline same policy')
 for k,r in sorted(d.items()):
   b=d['base']
   print(f"{k:12}",*(f"{r[x]*1000/r['rows']:.1f}"for x in ('group','deferred','exact')),f"{100*r['totalgap']/b['totalgap']:.2f}%",*(f"{100*(1-(r['rows']+r[x])/(b['rows']+b[x])):+.2f}%"for x in ('group','deferred')))
