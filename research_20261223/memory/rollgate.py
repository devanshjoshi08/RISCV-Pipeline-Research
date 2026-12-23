import csv,sys,statistics,collections
for f in sys.argv[1:]:
 base={}
 if f=='data/gate.0.csv':
   for r in csv.DictReader(open('data/lead.0.csv')):base[r['trace'],int(r['distance']),int(r['barrier'])]=r
 g=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(f)):
   d,k,m,late=map(int,[r['distance'],r['crossings'],r['model'],r['delayed']])
   g[r['stage']][r['trace']][d,k,m,late]=r
   if base and k<1 and not m:
      org=base[r['trace'],d,k+1]
      for col in ['cycles','gain','misses','saved']:assert org[col]==r[col],(col,org,r)
 print(f,'D=384 Δcycles points from no crossing → unlimited, →1,→2; D=1024 gap,1,2,4,8, prior line, page, ±8, stride, union, union-issue; residual after union, +one crossing, +two crossings')
 def values(d):
   x=lambda k,m=0,dist=1024,late=0,col='saved':int(d[dist,k,m,late][col])
   base=x(0,col='cycles')
   gap=lambda k,m=0,dist=1024,late=0:100*(x(k,m,dist,late)-x(0,0,dist))/base
   assert x(-1)==x(-1,col='gain')
   for dist in [384,1024]:
      for k in [0,1,2,4]:
         assert x(k,5,dist)>=x(k,0,dist)
      assert x(0,5,dist)>=x(0,5,dist,1)
   return [*(gap(k,0,384) for k in [-1,1,2]),*(gap(k) for k in [-1,1,2,4,8]),*(gap(0,m) for m in range(1,6)),gap(0,5,1024,1),*(gap(-1)-gap(k,5) for k in [0,1,2])]
 def show(k,v):print(f'{k:24}',*(f'{x:5.1f}' for x in v))
 for k,gt in g.items():
   eligible=[]
   for i,d in gt.items():
     if len(d)!=30:continue
     v=values(d);show(i,v)
     if int(d[384,0,0,0]['gain'])>=1000:eligible.append(v)
   if eligible:show(k+' '+str(len(eligible)),map(statistics.mean,zip(*eligible)))
