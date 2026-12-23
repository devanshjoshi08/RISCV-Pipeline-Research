import sys,csv,collections
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.Counter())
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(v) for k,v in r.items() if k not in ('trace','stage','depth','strict','n')})
   gs[int(r['depth']),int(r['strict']),int(r['n'])]+=v
   if int(r['bad']) and int(r['depth'])==4:
      print('bad',r['trace'],r['strict'],r['n'],r['bad'])
 print(path)
 for (d,s,n),r in sorted(gs.items()):
   if n==1 and s==0:print('signals',d,r['training'],r['solo'],r['constrained'],r['noise'])
   print(d,s,n,' '.join(f'{k}={v}' for k,v in r.items() if v and k not in ('training','solo','constrained','noise')))
