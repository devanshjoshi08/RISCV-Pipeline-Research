import csv,statistics,sys
rows=lambda p:list(csv.DictReader(open(p)))
d={}
for r in rows(sys.argv[1] if len(sys.argv)>1 else 'narrow.csv'):
 d[r['name'],int(r['width']),int(r['cap']),r['mode'],int(r['split'])]=r
if len(sys.argv)==1:
 for r in rows('limits.csv'):
  if r['mode']=='join' and r['slots']=='16' and r['ports']=='2' and r['retry']=='4' and (r['name'],32,64,'join',0) in d:
   assert int(r['cycles'])==int(d[r['name'],32,64,'join',0]['cycles'])
for path in ['pressure.csv','pressure2.csv']:
 for w in (16,32):
  print(f'{w} B',' '*14,' Q+4    Q+8  Q+16   Q+32  pack   W8   post   noLd  noCtl noCond  p80  Pre%    Hit/ki   Risk/ki')
  values=[]
  for n in sorted({r['name'] for r in rows(path)}):
   if (n,w,80,'join',1) not in d:continue
   b=int(d[n,w,64,'full',1]['cycles'])
   gain=lambda mode='full',cap=64:100*(1-int(d[n,w,cap,mode,1]['cycles'])/b)
   v=[gain(cap=c) for c in (68,72,80,96)]+[gain(mode=m) for m in ('join','equal8','post','noload','nocontrol','nobranch')]+[gain('join',80)]
   h=d[n,w,64,'join',1];v+=[100*int(h['precommit'])/max(1,int(h['groups']))]+[1000*int(h[m])/int(h['n']) for m in ('hit','risk')]
   values.append(v)
   print(f'{n[:20]:20s}',*(f'{x:5.2f}' for x in v[:12]),*(f'{x:7.4f}' for x in v[12:]))
  if values:
   for fn in statistics.mean,statistics.median:
    print(f'{fn.__name__:20s}',*(f'{fn(c):5.2f}' for c in list(zip(*values))[:12]),*(f'{fn(c):7.4f}' for c in list(zip(*values))[12:]))
