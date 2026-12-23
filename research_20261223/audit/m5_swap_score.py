from collections import defaultdict
import statistics as st
import csv
g=defaultdict(dict)
checks=defaultdict(set)
for seed in [1342,1551]:
 for q in [0,1]:
  for r in csv.DictReader(open(f'm5_swap_{seed}_{q}.csv')):
   d,h,i,k,l,m,s,a=map(int,[r[x] for x in 'length hits index rep late variant sham swap'.split()])
   assert l==q^a
   g[d,h,i,s][seed,k,m,a,l]=int(r['ns'])/int(r['n'])
   checks[seed,d,h,k].add((r['initial'],r['aliases'],r['final']))
assert all(len(t)==1 for t in checks.values())
print('delay hits index sham early late 25% 50% 75% earlyA earlyB minlayout maxlayout pass125 layouts')
for (d,h,i,s),v in sorted(g.items()):
 early=[];late=[];rat=[];bands=defaultdict(list);layouts=defaultdict(list)
 for fn,k,m,a,l in v:
  if l:continue
  x,y=v[fn,k,m,a,0],v[fn,k,m,a,1]
  early.append(x);late.append(y);rat.append(x/y);bands[a].append(x/y);layouts[m].append(x/y)
 q=st.quantiles(rat,n=4)
 bylayout=[st.median(t) for t in layouts.values()]
 print(d,h,i,s,' '.join('%.3f'%val for val in [st.median(early),st.median(late),*q,st.median(bands[0]),st.median(bands[1]),min(bylayout),max(bylayout)]),sum(x>1.25 for x in bylayout),len(bylayout))
