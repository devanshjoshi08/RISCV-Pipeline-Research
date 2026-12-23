import csv,sys
from statistics import median
from collections import defaultdict
for path in sys.argv[1:]:
 d=defaultdict(dict)
 for row in csv.DictReader(open(path)):
  r={k:int(x) for k,x in row.items()}
  d[r['pace'],r['delay'],r['hint'],r['negative']][r['rep'],r['phase']]=r['time']/r['n']
 print(path,'pace delay hint neg | p0 p32 p64 p96 | within-rep phase ratio, p64/0, p96/32, max/min')
 for k,x in sorted(d.items()):
    m=[median(v for (j,p),v in x.items()if p==u)for u in range(0,128,32)]
    a,b,c,z=[],[],[],[]
    for j in sorted({r for r,_ in x}):
        y=[x[j,p]for p in range(0,128,32)]
        a.append((y[0]+y[2])/(y[1]+y[3]));b.append(y[2]/y[0]);c.append(y[3]/y[1]);z.append(max(y)/min(y))
    print(*k,'|',*(f'{w:.1f}'for w in m),'|',*(f'{median(w):.3f}'for w in (a,b,c,z)))
