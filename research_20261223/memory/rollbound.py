import csv,sys,statistics,collections
for f in sys.argv[1:]:
 g=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(f)):
  g[r['stage']][r['trace']][r['policy']]=r
 print(f,'LB% UB% of request count, LB% UB% of discount cost; deep class count LB% UB%; LB gain%; UB minus LB points')
 def values(d):
   x=lambda p,k:int(d[p][k])
   assert x('all','gain')==x('upper','saved')
   for k in ('selected','mid','far','deep','cost'):assert x('lower',k)<=x('upper',k)<=x('all',k)
   ratio=lambda p,k:100*x(p,k)/max(1,x('all',k))
   return [*(ratio(p,k) for k in ['selected','cost','deep'] for p in ['lower','upper']),ratio('lower','saved'),ratio('upper','selected')-ratio('lower','selected')]
 def show(k,v):print(f'{k:24}',*(f'{x:5.1f}' for x in v))
 for k,gt in g.items():
   eligible=[]
   for i,d in gt.items():
     if len(d)!=3:continue
     v=values(d);show(i,v)
     if int(d['all']['gain'])>=1000:eligible.append(v)
   if eligible:show(k+' '+str(len(eligible)),map(statistics.mean,zip(*eligible)))
