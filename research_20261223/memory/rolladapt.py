import sys,collections,statistics,csv
for path in sys.argv[1:]:
  agg=collections.defaultdict(lambda:collections.defaultdict(list))
  limits={}
  if path=='data/adapt.9.csv':
    for r in csv.DictReader(open('data/skew.9.csv')):
      if r['model']=='mod':limits[r['trace']]=int(r['lost'])
  for r in csv.DictReader(open(path)):
    key=int(r['mode']),int(r['threshold'])
    if limits and not key[1]:assert limits[r['trace']]==int(r['lost'])
    c=lambda k:1000*int(r[k])/int(r['loads'])
    agg[key][r['stage']].append((c('lost'),c('moves'),c('lost')+12*c('moves'),c('lost')+36*c('moves')))
  print(path,'losses/k loads, moves/k, add12, add36')
  for k,v in agg.items():
    show=lambda rs:' '.join(f'{statistics.mean(x):.2f}' for x in zip(*rs))
    print(f'{str(k):9}',*(f'{s} {show(rs)}' for s,rs in v.items()))
