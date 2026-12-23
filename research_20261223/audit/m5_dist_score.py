import statistics as st,csv,sys
from collections import defaultdict
g=defaultdict(dict)
test=defaultdict(set)
for f in sys.argv[1:] or ['m5_dist.csv']:
 for r in csv.DictReader(open(f)):
  d,fp,mix,pad,extra,l,a,k=map(int,[r[i] for i in 'length fp mix pad extra redirect obs rep'.split()])
  g[d,fp,mix,pad,extra*(a+1)][f,k,l]=int(r['ns'])/int(r['n'])
  test[f,d,k].add((r['final'],r['aliases']))
assert all(len(t)==1 for t in test.values())
print('hash fp mix pad observe original redirected p25 p50 p75')
for key,r in sorted(g.items()):
 pairs=[(v,r[f,k,1]) for (f,k,l),v in r.items() if l==0]
 ratios=[s/t for s,t in pairs]
 print(*key,*('%.3f'%v for v in [st.median([s for s,t in pairs]),st.median([t for s,t in pairs]),*st.quantiles(ratios,n=4)]))
