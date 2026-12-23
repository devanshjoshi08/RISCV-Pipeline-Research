import csv,statistics as stat,sys,collections
def parse(f):
  for r in csv.DictReader(open(f)):
    for k in r:r[k]=int(r[k]) if k not in ('stage','trace') else r[k]
    yield r
base={(r['stage'],r['trace']):r for r in parse('data/fuse.v2.csv') if r['scope']==2 and r['limit']==0 and r['alu']==1}
groups=collections.defaultdict(list)
for r in parse(sys.argv[1]):
  s,i,m=(r[k] for k in ('stage','trace','mode'))
  if m==0:
    t=base[s,i];assert (r['raw1'],r['best'],r['worst'])==(t['all'],t['best'],t['worst'])
  groups[s,m].append(r)
for (s,m),rows in groups.items():
  totals={k:sum(r[k] for r in rows) for k in ('eligible','pat','tied','forced','empty','exact','changed','earlier','required')}
  print(s,m,len(rows),totals)
  results=collections.defaultdict(list)
  for r in rows:
    for key in ['raw1','worst','late','early','best']:
       results[key].append(100*(1-r[key]/r['raw0']))
  print(' ',*(f'{k}={stat.mean(vals):.3f}' for k,vals in results.items()))
  if m in (2,4):
     for j,r in enumerate(rows):print('  ',r['trace'],r['eligible'],r['exact'],r['empty'],r['forced'],*(round(results[k][j],3) for k in results))
