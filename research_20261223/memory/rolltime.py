import sys,csv,statistics,collections,math
for path in sys.argv[1:]:
  g=collections.defaultdict(lambda:collections.defaultdict(dict))
  for r in csv.DictReader(open(path)):
    g[r['stage']][r['trace']][r['policy']]=r
    assert int(r['probes'])==int(r['denied'])+int(r['split'])+int(r['loads'])
    assert int(r['denied'])==int(r['collisions'])+int(r['held'])
  print(path,'cycle reduction % vs mod, additional metrics for adapt vs warm linear, conflicts per 1k mod→adapt, extra transfer B per load')
  def scores(d):
    x=lambda p,k:int(d[p][k]);l=x('mod','loads')
    assert len({x(p,'loads') for p in d})==1
    ratio=lambda left,right:100*(1-x(left,'cycles')/x(right,'cycles'))
    return [*(ratio(p,'mod') for p in d),ratio('adapt','warm_linear'),*(1000*x(p,'collisions')/l for p in ('mod','adapt')),x('adapt','bytes')/l]
  for k,data in g.items():
    print(k,list(next(iter(data.values()))))
    v=[]
    for trace,d in data.items():
      a=scores(d);v.append(a);print(f'{trace:24}',*(f'{x:6.3f}' for x in a))
    print(f'{k:24}',*(f'{statistics.mean(x):6.3f}' for x in zip(*v)))
