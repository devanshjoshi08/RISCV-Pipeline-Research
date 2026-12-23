import csv,statistics,sys
data={}
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'pairs.csv')):
 data[r['name'],r['mode'],int(r['entries']),int(r['shift'])]=int(r['cycles'])
for fn in ('pressure.csv','pressure2.csv'):
 base={r['name']:int(r['cycles']) for r in csv.DictReader(open(fn)) if r['entries']=='64' and r['post']=='0' and r['ports']=='2' and r['mode']=='full'}
 print(' '*20,' Q+4    Q+8    Q+16  P16    P32    P64    S16    S32    S64    F16   F32    F64   P48a P48b P96a P96b')
 arr=[]
 for n,b in base.items():
  if (n,'freepair',64,6) not in data:continue
  gain=lambda mode='full',q=64,l=0:100*(1-data[n,mode,q,l]/data[n,'full',q if mode!='full' else 64,0])
  assert gain()==0 and data[n,'full',64,0]==b
  v=[gain(q=q) for q in (68,72,80)]+[gain(m,l=l) for m in ('pair','simple','freepair') for l in range(4,7)]+[gain('pair',q,l) for q in (48,96) for l in (4,5)]
  arr.append(v)
  print(f'{n[:20]:20s}',*(f'{v:5.2f}' for v in v))
 if arr:
  for f in statistics.mean,statistics.median:print(f'{f.__name__:20s}',*(f'{f(v):5.2f}' for v in zip(*arr)))
