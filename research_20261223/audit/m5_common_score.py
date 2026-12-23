from collections import defaultdict
import statistics as st
import csv,sys
g=defaultdict(dict)
checks=defaultdict(set)
for fn in sys.argv[1:] or ['m5_common.csv']:
 for r in csv.DictReader(open(fn)):
  d,h,i,k,l,m,s,a=map(int,[r[x] for x in 'length hits index rep late variant sham swap'.split()])
  g[d,h,i,s][fn,k,m,a,l]=int(r['ns'])/int(r['n'])
  checks[fn,d,h,k].add((r['initial'],r['aliases'],r['final']))
assert all(len(t)==1 for t in checks.values())
print('delay hits index sham early late 25% 50% 75% earlyonB0 earlyonB1 minlayout maxlayout')
for (d,h,i,s),v in sorted(g.items()):
 early=[];late=[];rat=[];bands=defaultdict(list);layouts=defaultdict(list)
 for fn,k,m,a,l in v:
  if l:continue
  x,y=v[fn,k,m,a,0],v[fn,k,m,a,1]
  early.append(x);late.append(y);rat.append(x/y);bands[a].append(x/y);layouts[m].append(x/y)
 q=st.quantiles(rat,n=4)
 bylayout=[st.median(t) for t in layouts.values()]
 print(d,h,i,s,' '.join('%.3f'%val for val in [st.median(early),st.median(late),*q,st.median(bands[0]),st.median(bands[1]),min(bylayout),max(bylayout)]))
