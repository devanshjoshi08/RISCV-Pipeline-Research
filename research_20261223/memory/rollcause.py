import sys,csv,collections,statistics
base={(r['trace'],int(r['gate']),r['kind']):int(r['span']) for r in csv.DictReader(open('data/helpermem.wa2.csv')) if r['exact']=='2'}
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.defaultdict(dict))
 for rr in csv.DictReader(open(path)):
   r={k:int(v) for k,v in rr.items() if k not in ('trace','stage')}
   gs[rr['stage'],r['gate'],r['request']][rr['trace']][r['allowed']]=r
 print(path,'cycle reduction vs demand (points) normal, marginal over normal for ready, store, prior, rfo, pending, hot, miss, all. Per1000 loads ready, store, prior, rfo, miss, exact, invert')
 def show(k,v):print(f'{k:25}',*(f'{x:6.2f}' for x in v))
 for (s,b,q),g in gs.items():
    scores=[]
    for t,d in g.items():
       if len(d)!=(2 if q==1 else 9):continue
       a=lambda k:base[t,b,k]
       x=lambda k:d[k]['span']
       if not q:
         for k,r in [(0,'merge'),(15,'hot'),(16,'miss'),(31,'bypass')]:assert x(k)==a(r),(t,b,k,x(k),a(r))
       for k in d:assert x(0)>=x(k)
       if q!=1:
          assert x(31)<=min(x(15),x(16)) and x(15)<=min(x(1),x(14))
       pct=lambda k,ref:100*(ref-x(k))/a('demand')
       v=[pct(0,a('demand')),*(pct(k,x(0)) if k in d else 0 for k in (1,2,4,8,14,15,16,31))]
       v.extend(1000*d[0][k]/d[0]['loads'] for k in ('ready','store','prior','rfo','primary','equal','invert'))
       if b==0 and q==0:show(t,v)
       scores.append(v)
    if scores:show(f'{s} b{b} q{q} {len(scores)}',map(statistics.mean,zip(*scores)))
