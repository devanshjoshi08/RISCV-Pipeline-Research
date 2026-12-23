import sys,csv,collections,statistics
base={(r['trace'],int(r['mode'])):int(r['cycles']) for r in csv.DictReader(open('data/writecheck.sp1.csv'))}
regular={(r['trace'],int(r['gate'])):int(r['span']) for r in csv.DictReader(open('data/helper.wa2.csv')) if r['name']=='normal'}
for path in sys.argv[1:]:
 gs=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(path)):
   gs[r['stage'],int(r['exact']),int(r['gate'])][r['trace']][r['kind']]=r
 print(path,'cycle reduction vs respective demand, original line/fill/store/byte/shadow/merge, exact line/byte/shadow/merge S32/S128/L8/L16/reset, +perfect bypass all/hot/miss over merge')
 def show(k,v):print(f'{k:25}',*(f'{x:6.2f}' for x in v))
 for (s,e,b),g in gs.items():
    scores=[]
    for t,d in g.items():
       if len(d)!=(13 if e else 7):continue
       x=lambda k:int(d[k]['span'])
       assert x('demand')==base[t,e+2],(t,e,b,x('demand'),base[t,e+2])
       if not e:assert x('line')==regular[t,b],(t,b,x('line'),regular[t,b])
       for k in (['s32','s128','l8','l16','reset'] if e else ['shadow']):
         assert x(k)>=x('merge')
       assert x('byte')>=x('shadow')>=x('merge')
       pct=lambda k,ref='demand':100*(x(ref)-x(k))/x('demand')
       if e:
          v=[*(pct(k) for k in ['line','byte','shadow','merge','s32','s128','l8','l16','reset']),*(pct(k,'merge') for k in ['bypass','hot','miss'])]
          if b==0:show(t,v)
       else:v=[pct(k) for k in ['line','fill','store','byte','shadow','merge']]
       scores.append(v)
    if scores:show(f'{s} e{e} b{b} {len(scores)}',map(statistics.mean,zip(*scores)))
