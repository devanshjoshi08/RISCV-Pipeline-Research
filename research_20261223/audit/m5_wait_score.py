from collections import defaultdict
import statistics as st
import csv,sys
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'm5_wait.csv')))
g=defaultdict(dict)
tests=defaultdict(set)
for r in rows:
 d,h,f,m,k=map(int,[r[x] for x in 'length hits first route rep'.split()])
 g[d,h,f,m][k]=int(r['ns'])/int(r['n'])
 tests[d,h,f,k].add((r['aliases'],r['final']))
assert max(map(len,tests.values()))==1
print('delay first aliases/64 direct early late idxE idxL early/late-q25 q50 q75 idxE/idxL-q25 q50 q75')
for d,f,h in sorted(set((d,f,h) for d,h,f,m in g)):
 vals=[g[d,h,f,m] for m in range(5)]
 assert all(len(t)==15 for t in vals)
 pair=[st.quantiles([a[k]/b[k] for k in a],n=4) for a,b in (vals[1:3],vals[3:5])]
 print(d,f,h,*['%.3f'%x for x in [*(st.median(t.values()) for t in vals),*pair[0],*pair[1]]])
