import collections,csv,math,statistics as st
def read(path):
 z=collections.defaultdict(dict)
 for d in csv.DictReader(open(path)):
  if int(d['lane'])==29:continue
  z[int(d['lane'])][d['name']]=(float(d['elapsed_ms']),d['hash'],int(d['waves']))
 return z
a,b=map(read,['bench.csv','repeat.csv'])
keys=sorted(a);assert keys==[22,23,24,25,26,27,28,30]
assert all(a[k][n][1:]==b[k][n][1:] for k in keys for n in a[k])
print('two orders reproduce all output hashes and wave counts')
print('name mean_ms paired_geomean paired_median wins order1_median order2_median')
def t(k,n):return (a[k][n][0]+b[k][n][0])/2
for name in sorted(a[keys[0]]):
 r=[t(k,name)/t(k,'tree')for k in keys]
 print(name,*[round(v,4) for v in [st.mean(t(k,name)for k in keys),st.geometric_mean(r),st.median(r),sum(v>1 for v in r),*(st.median(panel[k][name][0]/panel[k]['tree'][0] for k in keys) for panel in [a,b])]])
for ar in ['ar1','ar2']:
 n=min([n for n in a[keys[0]] if n.startswith(ar)],key=lambda name:st.mean(t(k,name)for k in keys))
 ratios=[t(k,n)/t(k,'tree') for k in keys]
 print('best fixed',n,'ratios',*[round(v,3) for v in ratios])
 print('per-case min',st.median(min(t(k,m) for m in a[k] if m.startswith(ar))/t(k,'tree') for k in keys))
