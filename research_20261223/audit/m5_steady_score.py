import statistics as st,sys,csv
from collections import defaultdict
g=defaultdict(list)
for filename in sys.argv[1:] or ['m5_steady.csv']:
 for r in csv.DictReader(open(filename)):
  v,h,k=map(int,[r[x] for x in 'variant hits phase'.split()])
  g[h,v,k].append(int(r['ns'])/int(r['n']))
print('h variant first1k next8k plateau1 plateau2 plateau3 q25 q50 q75')
for h,v in sorted(set((h,v) for h,v,k in g)):
 a=[st.median(g[h,v,k]) for k in (0,1,2,4,7)]
 b=st.quantiles([x for k in range(2,8) for x in g[h,v,k]],n=4)
 print(h,v,*['%.3f'%x for x in a+b])
