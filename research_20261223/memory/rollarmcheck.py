import sys,csv,collections
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.Counter())
 for r in csv.DictReader(open(path)):
   gs[int(r['bin'])]+=collections.Counter({k:int(v) for k,v in r.items() if k not in ('trace','stage','bin')})
 print(path)
 for b,r in sorted(gs.items()):print(b,dict(r))
