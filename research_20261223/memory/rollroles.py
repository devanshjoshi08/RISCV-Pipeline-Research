import sys,csv,collections,statistics
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.Counter())
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(v) for k,v in r.items() if k not in ('trace','stage','count')})
   gs[r['stage'],int(r['count'])]+=v
   gs['all',int(r['count'])]+=v
 print(path)
 for (s,n),r in sorted(gs.items()):
   if not n: print(s,n,r['total']);continue
   print(s,n,' '.join(f'{k}={v}' for k,v in r.items() if v and k not in ('simple','stable')))
