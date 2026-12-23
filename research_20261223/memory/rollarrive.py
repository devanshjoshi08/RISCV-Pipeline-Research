import csv,sys,statistics,collections
expected={}
for r in csv.DictReader(open('data/spatial.32.4.sp1.csv')):
 if r['gated']=='1' and r['policy']=='none':expected[r['trace']]=r
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(path)):
   key=tuple(int(r[x])for x in ['grain','gated','recent','mask'])
   gs[r['stage']][r['trace']][key]=r
   if key[1] and not key[3]:
     for x in ['cycles','misses','saved']:assert r[x]==expected[r['trace']][x]
 print(path,'group by grain, pathgated. % baseline cycles: load address, +store address, standalone loadV/storeV, incremental +loadV/+storeV/+ALU, latter three recent-only')
 for grain in [0,1]:
  for gated in [0,1]:
   for stage,values in gs.items():
      out=[]
      for t,d in values.items():
         if len(d)!=48:continue
         span=int(d[grain,gated,0,0]['cycles'])
         z=lambda mask,recent=0:int(d[grain,gated,recent,mask]['saved'])
         benefit=lambda a,b=0,r=0:100*(z(a,r)-z(b,r))/span
         v=[benefit(1),benefit(3,1),benefit(4),benefit(8),*(benefit(a,b,r) for r in [0,1] for a,b in [(7,3),(15,7),(31,15)])]
         if grain==0 and gated==0:print(f'{t:25}',*(f'{x:6.2f}'for x in v))
         out.append(v)
      if out:print(f'{stage:8} {len(out)} G{grain} B{gated}     ',*(f'{statistics.mean(x):6.2f}'for x in zip(*out)))
