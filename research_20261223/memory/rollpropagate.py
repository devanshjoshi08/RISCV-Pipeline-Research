import sys,csv,collections
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.Counter())
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(x) for k,x in r.items() if k not in ('trace','stage','mode','n')})
   gs[int(r['mode']),int(r['n'])]+=v
   if int(r['mode']) in (3,7) and (v['bad'] or (int(r['n'])==2 and (v['noise'] or v['conflicts']))):
      print('warn',r['trace'],r['mode'],r['n'],v['bad'],v['noise'],v['conflicts'],v['spbad'])
 print(path)
 for (mode,n),r in sorted(gs.items()):
   if n==1:print('signals',mode,' '.join(f'{k}={v}' for k,v in r.items() if v and k in ('rounds','empty','noise','derived','signals','tokens','conflicts','sp','spbad')))
   print(mode,n,' '.join(f'{k}={v}' for k,v in r.items() if v and k not in ('rounds','empty','noise','derived','signals','tokens','conflicts','sp','spbad')))
