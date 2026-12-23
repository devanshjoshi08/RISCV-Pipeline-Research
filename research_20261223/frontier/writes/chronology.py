import csv,statistics,sys
data={}
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'chronology.csv')):
 data[r['name'],r['mode'],int(r['entries']),int(r['shift'])]=r
for fn in ('pressure.csv','pressure2.csv'):
 base={r['name']:int(r['cycles']) for r in csv.DictReader(open(fn)) if r['entries']=='64' and r['post']=='0' and r['ports']=='2' and r['mode']=='full'}
 print(' '*20,' Q+4    Q+8   Q+16  D16   H16    E16    S16    B16   P16   D32   H32    E32   S32   B32   P32   D48  D96')
 arr=[]
 for n,b in base.items():
  if (n,'join',96,5) not in data:continue
  gain=lambda mode='full',q=64,l=0:100*(1-int(data[n,mode,q,l]['cycles'])/int(data[n,'full',q if mode!='full' else 64,0]['cycles']))
  assert gain()==0 and gain('check',l=4)==0
  if not int(data[n,'full',64,0]['slots']): assert int(data[n,'full',64,0]['cycles'])==b
  v=[gain(q=q) for q in (68,72,80)]+[gain(m,l=l) for l in (4,5) for m in ('join','opposite','even','single','equal8','post')]+[gain('join',q,5) for q in (48,96)]
  arr.append(v)
  print(f'{n[:20]:20s}',*(f'{v:5.2f}' for v in v))
 if arr:
  for f in statistics.mean,statistics.median:print(f'{f.__name__:20s}',*(f'{f(v):5.2f}' for v in zip(*arr)))
