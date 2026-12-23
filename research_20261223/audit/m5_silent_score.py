import statistics as st,csv,sys
from collections import defaultdict
g=defaultdict(dict)
test=defaultdict(set)
for f in sys.argv[1:] or ['m5_silent.csv']:
 for r in csv.DictReader(open(f)):
  a,b,c,d,e,h,k=map(int,[r[i] for i in 'length index late pad redirect hits rep'.split()])
  g[a,b,e,h][f,d,k,c]=int(r['ns'])/int(r['n'])
  test[f,a,h,k].add((r['final'],r['aliases']))
assert all(len(t)==1 for t in test.values())
print('hash index redirect hits early late p25 p50 p75')
for (a,b,e,h),r in sorted(g.items()):
 x=[(v,r[f,d,k,1]) for (f,d,k,c),v in r.items() if c==0]
 ratios=[s/t for s,t in x]
 print(a,b,e,h,*('%.3f'%v for v in [st.median([s for s,t in x]),st.median([t for s,t in x]),*st.quantiles(ratios,n=4)]))
