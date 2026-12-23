import sys,csv,collections,statistics
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.Counter())
 traces=collections.defaultdict(dict)
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(v) for k,v in r.items() if k not in ('trace','stage','q')})
   gs[r['stage'],int(r['q'])]+=v
   gs['all',int(r['q'])]+=v
   traces[r['trace']][int(r['q'])]=v
 print(path)
 for t,rs in traces.items():
    if len(rs)!=8:continue
    print(f'{t:25}',*(f"{rs[k]['late']/1200:.3f}" for k in range(7)),*(f"{rs[k]['late3']/1200:.3f}" for k in [0,6]),rs[0]['stack'],rs[0]['rmw'])
    assert rs[0]['late']>=rs[1]['late']>=rs[2]['late']>=rs[3]['late']
    assert rs[6]['late']<=min(rs[2]['late'],rs[4]['late'],rs[5]['late'])
 for (s,n),r in sorted(gs.items()):
   if s!='all' and n not in (0,6):continue
   print(s,n,' '.join(f'{k}={v}' for k,v in r.items() if v and k not in ('alias',)))
