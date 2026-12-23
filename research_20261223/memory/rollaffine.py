import sys,csv,collections,statistics
base={(r['trace'],int(r['gate'])):int(r['span']) for r in csv.DictReader(open('data/helpermem.wa2.csv')) if r['exact']=='2' and r['kind']=='demand'}
oracle={(r['trace'],int(r['gate']),int(r['allowed']),int(r['kind'])):int(r['span']) for r in csv.DictReader(open('data/witness.wa2.csv'))}
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.defaultdict(dict))
 for rr in csv.DictReader(open(path)):
   r={k:int(v) for k,v in rr.items() if k not in ('trace','stage')}
   gs[rr['stage'],r['gate']][rr['trace']][r['kind'],r['allowed']]=r
 print(path,'cycle reduction in original demand points. Pending/all. Base PC+loc+avd, marginal over base reverse, scale, linear, all, all+any.')
 def show(k,v):print(f'{k:25}',*(f'{x:7.3f}' for x in v))
 for (s,b),g in gs.items():
    scores=[]
    for t,d in g.items():
       if len(d)!=13:continue
       x=lambda k,m:d[k,m]['span']
       a=base[t,b]
       for m in (0,14,31):
          k=14 if m else 0
          assert x(k,m)==oracle[t,b,m,k],(t,b,m,x(k,m),oracle[t,b,m,k])
       v=[]
       for m in (14,31):
         kinds=[78,142,270,462,494]
         v.append(100*(x(0,0)-x(14,m))/a)
         v.extend(100*(x(14,m)-x(k,m))/a for k in kinds)
         assert x(494,m)<=x(462,m)<=min(x(k,m) for k in kinds[:3])
       if b==0:show(t,v)
       scores.append(v)
    if scores:show(f'{s} b{b} {len(scores)}',map(statistics.mean,zip(*scores)))
