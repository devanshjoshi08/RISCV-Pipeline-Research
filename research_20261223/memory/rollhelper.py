import csv,sys,collections,statistics
ref={(r['trace'],int(r['barrier'])):r for r in csv.DictReader(open('data/lead.wa2.csv')) if r['distance']=='384'}
for path in sys.argv[1:]:
 rows=collections.defaultdict(lambda:collections.defaultdict(dict))
 for r in csv.DictReader(open(path)):rows[r['stage'],int(r['gate'])][r['trace']][r['name']]=r
 print(path,'baseline cycle reduction %, perfect address, helper with no fill edges, ideal, normal, K1/K2/K4, hit-only, miss-only, address patterns, residual K1 any/readable/value candidate')
 labels=['perfect','bare','ideal','normal','k1','k2','k4','hits','misses','addr']
 def show(k,v):print(f'{k:23}',*(f'{x:5.1f}' for x in v))
 for (s,b),g in rows.items():
  scores=[]
  for t,d in g.items():
   if len(d)!=13:continue
   z=ref[t,b]
   x=lambda p,k='span':int(d[p][k]);c=x('perfect','base')
   assert x('perfect')==c-int(z['saved'])
   assert x('normal')>=x('ideal')>=x('bare')>=x('perfect')
   assert x('normal')>=x('k1')>=x('k2')>=x('k4')>=x('perfect')
   assert x('normal')>=x('addr')>=x('learnable')>=x('scalar')>=x('plus')>=x('perfect')
   v=[*(100*(c-x(p))/c for p in labels),*(100*(x('addr')-x(p))/c for p in ['plus','scalar','learnable'])]
   scores.append(v)
   if b==0:show(t,v)
  if scores:show(s+' gate'+str(b)+' '+str(len(scores)),map(statistics.mean,zip(*scores)))
