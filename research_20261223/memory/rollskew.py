import sys,collections,statistics,csv
for f in sys.argv[1:]:
  gs=collections.defaultdict(lambda:collections.defaultdict(dict))
  for row in csv.DictReader(open(f)):
    id=row['stage'],row['trace'];gs[id[0]][id[1]][row['model']]=1000*int(row['lost'])/int(row['loads'])
  for k,t in gs.items():
    names=list(next(iter(t.values())).keys())
    if f=='data/skew.9.csv':
      for row in csv.DictReader(open('data/pairs.'+k+'.csv')):
        if row['bytes']=='8' and row['share']=='1':
          assert t[row['trace']]['fold' if int(row['xor']) else 'mod']==1000*int(row['lost'])/int(row['loads'])
    print(k,','.join(names))
    for id,r in t.items():print(f'{id:24}',*(f'{x:6.2f}' for x in r.values()))
    print(f'{k:24}',*(f'{statistics.mean(a):6.2f}' for a in zip(*(x.values() for x in t.values()))))
