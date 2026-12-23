import sys,csv,collections,statistics
base={(r['trace'],int(r['mode'])):int(r['cycles']) for r in csv.DictReader(open('data/writecheck.sp1.csv'))}
oracle={(r['trace'],int(r['gate'])):int(r['span']) for r in csv.DictReader(open('data/helpermem.wa2.csv')) if r['exact']=='2' and r['kind']=='merge'}
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.defaultdict(dict))
 for rr in csv.DictReader(open(path)):
   r={k:int(v) for k,v in rr.items() if k not in ('trace','stage')}
   gs[rr['stage'],r['gate']][rr['trace']][r['split'],r['mode']]=r
 print(path,'base delta original line / exact / helper. Helper, marginal split projection data-only, addr-only, neither, STO-addr ownership, data-only+ownership, minimum. ld / st / uses per ki. Late% data addr')
 def show(k,v):print(f'{k:25}',*(f'{x:7.3f}' for x in v))
 for (s,b),g in gs.items():
    scores=[]
    for t,d in g.items():
       if len(d)!=12:continue
       x=lambda k,m:d[k,m]['span']
       for m in [0,1,2]:
          a=oracle[t,b] if m==2 else base[t,2+2*m]
          assert x(0,m)==a,(t,m,x(0,m),a)
          assert x(1,m)<=x(0,m)
       v=[100*(1-x(1,m)/x(0,m)) for m in [0,1,2]]
       v.append(100*(1-x(1,2)/x(1,1)))
       v.extend(100*(x(1,2)-x(1,m))/x(1,1) for m in range(3,9))
       assert x(1,5)<=x(1,8)<=min(x(1,3),x(1,4))
       z=d[1,2]
       v.extend(z[k]/1200 for k in ['ldupd','stupd','edges'])
       v.append(100*z['late']/max(1,z['stores']))
       v.extend(100*z[k]/max(1,z['late']) for k in ['late_data','late_addr'])
       if b==0:show(t,v)
       scores.append(v)
    if scores:show(f'{s} b{b} {len(scores)}',map(statistics.mean,zip(*scores)))
