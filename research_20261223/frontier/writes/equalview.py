import csv,sys,statistics
read=lambda p:list(csv.DictReader(open(p)))
data={(r['name'],int(r['width']),int(r['cap']),r['mode']):r for r in read(sys.argv[1] if len(sys.argv)>1 else 'equal.csv')}
if len(sys.argv)==1:
 for r in read('narrow.csv'):
  k=r['name'],int(r['width']),int(r['cap']),r['mode']
  if k in data:assert r['cycles']==data[k]['cycles']
for phase in ['pressure.csv','pressure2.csv']:
 a=[]
 print(' '*20,'64x8    72x8   80x8   88x8   96x8  100x8  67x16  72x16  80x16  96x16    D16   H16    Eq8   post    D8   split8')
 for n in sorted({r['name'] for r in read(phase)}):
  if (n,8,64,'join') not in data:continue
  get=lambda w,c=64,m='full':int(data[n,w,c,m]['cycles'])
  gain=lambda w,c=64,m='full':100*(1-get(w,c,m)/get(16))
  b=data[n,8,64,'full']
  v=[gain(8,c) for c in (64,72,80,88,96,100)]+[gain(16,c) for c in (67,72,80,96)]+[gain(16,m=m) for m in ('join','opposite','equal8','post')]+[gain(8,m='join'),100*int(b['wide'])/int(b['stores'])]
  a.append(v)
  print(f'{n[:20]:20s}',*(f'{x:6.2f}' for x in v))
 if a:
  for f in statistics.mean,statistics.median:print(f'{f.__name__:20s}',*(f'{f(c):6.2f}' for c in zip(*a)))
