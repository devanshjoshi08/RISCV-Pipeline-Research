import sys,csv,collections
base={r['trace']:r for r in csv.DictReader(open('data/hazard.v2.csv')) if r['q']=='0'}
proof={r['trace']:r for r in csv.DictReader(open('data/proofhazard.v2.csv')) if r['depth']=='4' and r['strict']=='0' and r['misc']=='1' and r['tolerance']=='0'}
for path in sys.argv[1:]:
 gs=collections.defaultdict(collections.Counter)
 trials=collections.defaultdict(dict)
 for r in csv.DictReader(open(path)):
   v=collections.Counter({k:int(x) for k,x in r.items() if k not in ('trace','stage','mode','predictor')})
   trials[r['trace']][int(r['mode']),r['predictor']]=v
 print(path)
 metrics=('late','after','extra','wait')
 algs=('none','distance','writer','path','strict','latest','p-d','p-w','p-s')
 for t,rs in trials.items():
    if len(rs)!=54:continue
    for (mode,alg),v in rs.items():
       assert v['hard']==0
       assert v['after0']<=v['late0'] or alg.startswith('p-')
       for field in metrics:
          assert v[field+'0']<=v[field+'1']
          if mode<3:assert v[field+'0']==v[field+'1']
       if mode==0 and alg=='none':assert v['late0']==int(base[t]['late']) and v['after0']==int(base[t]['late3'])
       if alg.startswith('p-'):
          a={'p-d':'distance','p-w':'writer','p-s':'strict'}[alg]
          for field in metrics:
             outerlo=rs[mode,'path'][field+'0']-rs[mode,a][field+'1']
             outerhi=rs[mode,'path'][field+'1']-rs[mode,a][field+'0']
             assert outerlo<=v[field+'0']<=v[field+'1']<=outerhi,(mode,t,alg,field)
       if alg!='none' and not alg.startswith('p-'):
          v=rs[mode,alg]
          for field in ('late','after'):
             assert v[field+'1']<=rs[mode,'none'][field+'1']
       gs[mode,alg].update(v)
    interval=lambda m,a,k='late':(rs[m,a][k+'0'],rs[m,a][k+'1'])
    print(f'{t:25}',*(f"{a} {interval(0,a)[0]} {interval(2,a)[0]} {interval(5,a)}" for a in ('none','path','p-w')))
 for mode in range(6):
   for alg in algs:
     if mode in (1,3,4) and alg not in ('none','path','p-w'):continue
     r=gs[mode,alg]
     print(mode,alg,' '.join(f"{k}={r[k+'0']}…{r[k+'1']}" for k in metrics),'multi=',r['multi'],'outside=',r['outside'])
