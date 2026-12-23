import sys,csv,collections
base={(r['trace'],int(r['mode']),r['predictor']):r for r in csv.DictReader(open('data/mdpcover.v2.csv'))}
fields=['late','after','extra','wait']
for path in sys.argv[1:]:
  gs=collections.defaultdict(collections.Counter);trials=collections.defaultdict(dict)
  for r in csv.DictReader(open(path)):
    d=collections.Counter({k:int(x) for k,x in r.items() if k not in ('trace','stage','mode','misc','variant','predictor')})
    trials[r['trace']][int(r['misc']),int(r['mode']),int(r['variant']),r['predictor']]=d
  print(path)
  for trace,v in trials.items():
    if len(v)!=120:continue
    for (misc,m,b,a),q in v.items():
       orig=base[trace,m,a]
       for k in fields:
          lo=q[k+'0'];hi=q[k+'1'];assert lo<=hi
          if not m and b==0:assert lo==int(orig[k+'0']) and hi==int(orig[k+'1'])
          if b!=1:
             ref=v[misc,m,1,a]
             assert ref[k+'0']<=lo<=hi<=ref[k+'1']
          if b in (0,3):
             ref=v[misc,m,4,a]
             assert ref[k+'0']<=lo<=hi<=ref[k+'1']
          if b!=1:
             ref=v[misc,m,2,a]
             assert ref[k+'0']<=lo<=hi<=ref[k+'1']
       if misc:gs[m,b,a].update(q)
    interval=lambda m,b,a='p-w':(v[1,m,b,a]['late0'],v[1,m,b,a]['late1'])
    print(f'{trace:25}',interval(0,0),interval(0,2),interval(4,0),interval(4,2),interval(4,3),v[1,4,2,'p-w']['bad'])
  for (m,b,a),d in sorted(gs.items()):
     if b not in (0,2,3) or (a!='p-w' and b!=2):continue
     print(m,b,a,' '.join(f"{k}={d[k+'0']}…{d[k+'1']}" for k in fields),'bad',d['bad'])
