import csv,sys,statistics,collections
expected={}
for f in ['data/lead.0.csv','data/lead.sp1.csv']:
 for r in csv.DictReader(open(f)):
  if int(r['distance'])==1024 and int(r['barrier']) and (r['stage'] in ('first','fresh') or 'sp1' in f):expected[r['trace']]=r
for f in sys.argv[1:]:
 if 'wa2' in f:
   expected={r['trace']:r for r in csv.DictReader(open('data/lead.wa2.csv')) if r['distance']=='1024' and r['barrier']=='1'}
 g=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(f)):
  trace=r['trace'];g[r['stage'],int(r['gated'])][trace][r['policy']]=r
  if trace in expected and r['policy']=='none' and r['gated']=='1':
    for col in ['cycles','misses','saved']:assert r[col]==expected[trace][col],(trace,col,r[col],expected[trace][col])
 ps=['freq','cost','lead','cross','gate','stall','last']
 print(f,'extra cycles removed %, full oracle, '+', '.join(ps)+', gated vs cost pp, issued/request, cost precision %, gate precision %')
 for (s,b),tr in g.items():
  out=[]
  for t,d in tr.items():
    if len(d)!=9:continue
    x=lambda p,k:int(d[p][k])
    assert len({x(p,'issued')for p in ps})==1
    c=lambda p:100*(x(p,'saved')-x('none','saved'))/x('none','cycles')
    vals=[c('full'),*map(c,ps),c('gate')-c('cost'),x('cost','issued')/max(1,x('none','misses')),*(100*x(p,'hit')/max(1,x(p,'issued')) for p in ['cost','gate'])]
    print(f'{t:23} {b}',*(f'{x:6.2f}'for x in vals))
    out.append(vals)
  if out:print(f'{s:10} {len(out):2} gated {b}',*(f'{statistics.mean(v):6.2f}' for v in zip(*out)))
