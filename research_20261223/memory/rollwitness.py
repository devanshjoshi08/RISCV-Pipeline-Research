import sys,csv,collections,statistics
base={(r['trace'],int(r['gate'])):int(r['span']) for r in csv.DictReader(open('data/helpermem.wa2.csv')) if r['exact']=='2' and r['kind']=='demand'}
oracle={(r['trace'],int(r['gate']),int(r['allowed'])):int(r['span']) for r in csv.DictReader(open('data/cause.wa2.csv')) if r['request']=='2'}
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.defaultdict(dict))
 for rr in csv.DictReader(open(path)):
   r={k:int(v) for k,v in rr.items() if k not in ('trace','stage')}
   gs[rr['stage'],r['gate']][rr['trace']][r['kind'],r['allowed']]=r
 print(path,'cycle reduction vs merge in original demand points. Pending/all. Unlimited, scalar, PC4+stride, location, delta4, PC+location+delta, plus recent, plus any.')
 def show(k,v):print(f'{k:25}',*(f'{x:6.2f}' for x in v))
 for (s,b),g in gs.items():
    scores=[]
    for t,d in g.items():
       if len(d)!=(17 if b else 23):continue
       x=lambda k,m:d[k,m]['span']
       a=base[t,b]
       for m in (0,14,31):assert x(0,m)==oracle[t,b,m],(t,b,m,x(0,m),oracle[t,b,m])
       pct=lambda k,m:100*(x(0,0)-x(k,m))/a
       v=[]
       for m in (14,31):
         kinds=[0,1,2,4,8,14,30,46]
         v.extend(pct(k,m) for k in kinds)
         assert x(0,m)<=x(1,m)<=x(46,m)<=x(30,m)<=x(14,m)<=min(x(k,m) for k in (2,4,8))
       if b==0:
          v.extend(pct(k,m) for m in (2,4) for k in (1,14,46))
          show(t,v)
       scores.append(v)
    if scores:show(f'{s} b{b} {len(scores)}',map(statistics.mean,zip(*scores)))
