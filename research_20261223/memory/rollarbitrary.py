import csv,sys,collections,statistics
ref={(r['trace'],int(r['slots'])):r for r in csv.DictReader(open('data/capacity.wa2.csv')) if r['distance']=='384' and r['class']=='13'}
for path in sys.argv[1:]:
 g=collections.defaultdict(list)
 for r in csv.DictReader(open(path)):
   x=lambda k:int(r[k])
   t=r['trace'];p=x('policy');k=x('slots')
   if p==4:
     z=ref[t,k]
     for u,v in [('base','base'),('free','unlimited'),('lower','lower'),('reserve','list'),('strict','list')]:
       assert x(u)==int(z[v]),(t,k,u,x(u),z[v])
   ratio=lambda a,b:100*(x(a)-x(b))/x('base')
   v=[ratio('base','free'),ratio('lower','free'),ratio('reserve','free'),ratio('strict','free'),ratio('reserve','lower'),ratio('base','reserve'),x('pending'),x('scans')/max(1,x('misses')),x('maxwait')]
   g[p,k].append((r['stage'],t,v))
 print(path,'unbounded gain%, lower cost%, reserve cost%, append cost%, reserve−bound%, reserve net gain%, open peak and scans/job, maxwait')
 def show(k,v):print(f'{k:24}',*(f'{x:6.2f}'for x in v))
 for k,rows in g.items():
   if k in [(0,8),(2,8)]:
    for s,t,v in rows:show(t,v)
   for stage in ['first','fresh','v2','phase2','all']:
    use=[v for s,t,v in rows if stage=='all' or stage==s]
    if use:show(stage+' '+str(k),map(statistics.mean,zip(*use)))
