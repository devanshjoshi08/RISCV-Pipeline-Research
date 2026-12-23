import csv,sys,collections
for path in sys.argv[1:]:
 gs=collections.defaultdict(collections.Counter)
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(x) for k,x in r.items() if k not in ('kernel','ordering','mode','strict')})
   gs[int(r['ordering']),int(r['mode']),int(r['strict'])]+=v
   assert not any(v[k] for k in ('bad','falsemask','falsedata','missing','errors','spbad','noise')),(r['kernel'],r['ordering'],r['mode'],r['strict'])
   if r['ordering']=='1' and r['mode']=='4' and r['strict']=='0':print(r['kernel'],v['sites'],v['den'],v['exact'],v['wronglast'])
 for (o,m,s),r in sorted(gs.items()):
   if o==0 and m not in (1,4):continue
   if o==2 and s:continue
   print(o,m,s,' '.join(f'{a}={v}' for a,v in r.items() if v))
