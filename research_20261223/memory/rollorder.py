import sys,csv,collections
for path in sys.argv[1:]:
 gs=collections.defaultdict(collections.Counter)
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(x) for k,x in r.items() if k not in ('trace','stage','order','strict','n')})
   gs[int(r['order']),int(r['strict']),int(r['n'])]+=v
 print(path)
 for (mode,s,n),r in sorted(gs.items()):
   print(mode,s,n,' '.join(f'{k}={v}' for k,v in r.items() if v and (not mode and not s or k not in ('length','reverse','conflict'))))
