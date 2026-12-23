import statistics as st,csv,sys
from collections import defaultdict
g=defaultdict(dict)
test=defaultdict(set)
for f in sys.argv[1:] or ['m5_help.csv']:
 for r in csv.DictReader(open(f)):
  fp,op,pad,l,a,k=map(int,[r[i] for i in 'fp op pad redirect obs rep'.split()])
  g[fp,op,l][f,k,pad,a]=int(r['ns'])/int(r['n'])
  test[f,k].add((r['final'],r['aliases']))
assert all(len(t)==1 for t in test.values())
print('fp op redirected offset0 1 4 8 24 64 4096 ratio24/0_q25 median q75')
for key,r in sorted(g.items()):
 t=[st.median(v for (f,k,p,z),v in r.items() if z==a) for a in [0,1,4,8,24,64,4096]]
 ratios=[v/r[f,k,p,0] for (f,k,p,z),v in r.items() if z==24]
 print(*key,*('%.2f'%v for v in [*t,*st.quantiles(ratios,n=4)]))
