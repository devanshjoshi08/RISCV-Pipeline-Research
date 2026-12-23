from collections import defaultdict
import statistics as st
import csv,sys
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'm5_alias.csv')))
g=defaultdict(dict)
for r in rows:
 v,m,h,k=map(int,[r['variant'],r['mode'],r['high'],r['rep']])
 g[v,m,h][k]=int(r['ns'])/int(r['n'])
print('variant mode equal unequal ratio p25 p75')
for v,m in sorted(set((v,m) for v,m,h in g)):
 a,b=g[v,m,0],g[v,m,1]
 assert len(a)==len(b)==15
 ratios=[b[k]/a[k] for k in a]
 q1,q2,q3=st.quantiles(ratios,n=4)
 print(v,m,*['%.3f'%x for x in (st.median(a.values()),st.median(b.values()),q2,q1,q3)])
