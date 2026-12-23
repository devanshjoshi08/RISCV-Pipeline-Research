from collections import defaultdict
import sys
g=defaultdict(dict)
for r in sys.stdin:
 if r.startswith('hash'):continue
 t=r.split();d,fp,m,p,x=map(int,t[:5]);g[d,fp,m,x][p]=float(t[8])
print('hash fp mix obs',*sorted(next(iter(g.values()))))
for k,v in sorted(g.items()):print(*k,*('%.2f'%v[p] for p in sorted(v)))
