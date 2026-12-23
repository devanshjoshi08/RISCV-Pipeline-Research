import csv,sys,statistics,collections
for f in sys.argv[1:]:
 g=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(f)):
  g[r['stage']][r['trace']][int(r['distance']),int(r['barrier'])]=r
 print(f,'gain%, LB% UB% requests, LB% deep, coverage% D0,128,384,1024gated; at D384 possible ungated/gated% required; D1024 gated possible% required, EDF dropped %, MSHR peak; additional cycles D384 ungated vs D1024 gated pp')
 def values(d):
   x=lambda k,dist=1024,b=0:int(d[dist,b][k]);pct=lambda k,base,dist=1024,b=0:100*x(k,dist,b)/max(1,x(base))
   cv=lambda dist,b=0:pct('saved','gain',dist,b)
   assert x('saved')==x('gain')
   for dist in sorted({a for a,_ in d}):
      assert x('saved',dist,1)<=x('saved',dist,0)
      assert x('possible',dist,1)<=x('possible',dist,0)
   return [pct('gain','cycles'),pct('mandatory','misses'),pct('upper','misses'),pct('mandatory_deep','deep'),cv(0),cv(128),cv(384),cv(1024,1),pct('possible','mandatory',384),pct('possible','mandatory',384,1),pct('possible','mandatory',1024,1),pct('edf_late','mandatory'),x('peak'),100*(x('saved',384)-x('saved',1024,1))/x('cycles')]
 def show(k,v):print(f'{k:24}',*(f'{x:5.1f}' for x in v))
 for k,gt in g.items():
   eligible=[]
   for i,d in gt.items():
     if len(d)!=18:continue
     v=values(d);show(i,v)
     if int(d[0,0]['gain'])>=1000:eligible.append(v)
   if eligible:show(k+' '+str(len(eligible)),map(statistics.mean,zip(*eligible)))
