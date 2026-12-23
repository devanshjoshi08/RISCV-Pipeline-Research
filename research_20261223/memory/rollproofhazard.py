import sys,csv,collections
controls={(r['trace'],int(r['q'])):r for r in csv.DictReader(open('data/hazard.v2.csv'))}
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.Counter())
 trials=collections.defaultdict(dict)
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(x) for k,x in r.items() if k not in ('trace','stage','depth','strict','misc','tolerance')})
   key=tuple(int(r[k]) for k in ('depth','strict','misc','tolerance'))
   gs[key]+=v
   trials[r['trace']][key]=v
   assert v['raw']==int(controls[r['trace'],0]['late'+(r['tolerance'] if key[-1] else '')])
 print(path)
 for t,rs in trials.items():
    if len(rs)!=36:continue
    for (d,s,m,k),r in rs.items():
      for ref in ((0,s,m,k),(d,0,m,k)):
          a=rs[ref]
          assert a['minimum']<=r['minimum']<=r['maximum']<=a['maximum'],(t,(d,s,m,k),ref,r,a)
    print(f'{t:25}',rs[4,0,0,0]['raw'],*(f"{rs[4,s,m,0]['minimum']}-{rs[4,s,m,0]['maximum']}" for m in (0,1) for s in (0,2)))
 for (d,s,m,k),r in sorted(gs.items()):
    if d==4 or not k:print(d,s,m,k,' '.join(f'{a}={v}' for a,v in r.items() if v))
