import csv,sys,statistics,collections
for f in sys.argv[1:]:
 g=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(f)):
  g[r['stage']][r['trace']][r['policy']]=r
 print(f,'all gain%, isolated cover%, zero cover%, cross, indispensable #%, cost%, hidden%, headless%, restore gain%, union%, same single%, same both%, head%, class matched vs reverse points')
 def values(d):
   x=lambda p,k:int(d[p][k]);ratio=lambda p,k,b:100*x(p,k)/max(1,b)
   a=lambda k:x('all',k);r=lambda p:ratio(p,'saved',a('gain'))
   for p in ['same_random','same_stall','same_single','same_both']:
     for col in ['mid','far','deep','selected','cost']:assert x('reverse',col)==x(p,col)
   return [100*a('gain')/a('cycles'),r('isolated'),r('zero'),100-r('isolated')-r('zero'),ratio('reverse','selected',a('selected')),ratio('reverse','cost',a('cost')),100*a('hidden')/max(1,x('reverse','selected')),100*a('headless')/max(1,x('reverse','selected')),r('reverse'),r('union'),r('same_single'),r('same_both'),r('head'),100*(x('reverse','saved')-x('same_both','saved'))/a('cycles')]
 def show(k,v):print(f'{k:24}',*(f'{x:5.1f}' for x in v))
 for k,gt in g.items():
   eligible=[]
   for i,d in gt.items():
     if len(d)!=11:continue
     v=values(d);show(i,v)
     if int(d['all']['gain'])>=1000:eligible.append(v)
   if eligible:show(k+' '+str(len(eligible)),map(statistics.mean,zip(*eligible)))
