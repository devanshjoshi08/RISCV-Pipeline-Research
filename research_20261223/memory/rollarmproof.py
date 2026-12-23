import sys,csv,collections
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.Counter())
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(v) for k,v in r.items() if k not in ('trace','stage','depth','strict','n')})
   gs[int(r['depth']),int(r['strict']),int(r['n'])]+=v
   if (int(r['bad']) or int(r['falsemask']) or int(r['falsedata']) or int(r['mismatch'])) and int(r['depth'])==4 and int(r['strict']):
      print('bad',r['trace'],r['n'],r['bad'],r['falsemask'],r['falsedata'],r['mismatch'])
 print(path)
 for (d,s,n),r in sorted(gs.items()):
   if n==2 and s==0:print('signals',d,r['stores'],r['dupes'],r['eligible'],r['checked'],r['mismatch'],r['noise'])
   print(d,s,n,' '.join(f'{k}={v}' for k,v in r.items() if v and k not in ('stores','dupes','eligible','checked','mismatch','noise')))
