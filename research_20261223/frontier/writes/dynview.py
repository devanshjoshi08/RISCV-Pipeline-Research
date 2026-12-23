import csv,statistics,sys
data={}
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'dyads.csv')):
 data[r['name'],r['mode'],int(r['entries']),int(r['shift'])]=r
for fn in ('pressure.csv','pressure2.csv'):
 base={r['name']:int(r['cycles']) for r in csv.DictReader(open(fn)) if r['entries']=='64' and r['post']=='0' and r['ports']=='2' and r['mode']=='full'}
 print(' '*20,' Q+4    Q+8   Q+16  D16    G16    E16    H16    L16    C16   D32   G32    E32   H32   L32   C32   pack%')
 arr=[]
 for n,b in base.items():
  if (n,'codec',64,5) not in data:continue
  gain=lambda mode='full',q=64,l=0:100*(1-int(data[n,mode,q,l]['cycles'])/b)
  assert gain()==0 and gain('nomerge',l=4)==0
  v=[gain(q=q) for q in (68,72,80)]+[gain(m,l=l) for l in (4,5) for m in ('dyad','greedy','parity','half','late','committed')]
  row=data[n,'dyad',64,4]
  v.append(100*int(row['merges'])/max(1,int(row['stores'])))
  arr.append(v)
  print(f'{n[:20]:20s}',*(f'{v:5.2f}' for v in v))
 if arr:
  for f in statistics.mean,statistics.median:print(f'{f.__name__:20s}',*(f'{f(v):5.2f}' for v in zip(*arr)))
