import csv,sys,statistics,collections
for f in sys.argv[1:]:
 g=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(f)):
  g[r['stage']][r['trace']][r['policy']]=r
 print(f,'fraction of all gain%, final value = delta cycle percentage points of paired vs single_slack')
 for k,gt in g.items():
   good=[d for d in gt.values() if len(d)==35 and int(d['all']['gain'])>=1000]
   if not good:continue
   ps=['random','single','slack','single_slack','fast','single_fast','paired']
   print(k,len(good),*ps)
   for stem in ['equal_','p10_','p30_','p50_']:
     points=[]
     for d in good:
        for p in ps[1:]:
          assert all(d[stem+p][key]==d[stem+'random'][key] for key in ['cost','mid','far','deep'])
        size=int(d['all']['cycles'])
        gmax=int(d['all']['gain'])
        rs=[int(d[stem+p]['saved']) for p in ps]
        points.append([*(100*x/gmax for x in rs),100*(rs[-1]-rs[3])/size,100*(rs[4]-rs[3])/size])
     print(stem,*(f'{statistics.mean(v):6.2f}' for v in zip(*points)))
