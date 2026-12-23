import csv,statistics
data={}
for r in csv.DictReader(open('split.csv')):
 n=r['name'];data[n,r['mode'],int(r['entries']),int(r['sq']),int(r['shift'])]=int(r['cycles'])
for fn in ('pressure.csv','pressure2.csv'):
 base={r['name']:int(r['cycles']) for r in csv.DictReader(open(fn)) if r['entries']=='64' and r['post']=='0' and r['ports']=='2' and r['mode']=='full'}
 print(' '*20,' 80ent 96ent F8    F16   F32   F64   O8    O16   O32   O64   S48   S56   S64    S96   C48    C56    C64')
 arr=[]
 for n,b in base.items():
  if (n,'full',32,64,6) not in data:continue
  gain=lambda mode='full',q=64,s=0,l=0:100*(1-data[n,mode,q,s,l]/b)
  assert gain()==0
  v=[gain(q=80),gain(q=96)]+[gain(m,l=l) for m in ('flex','pack') for l in range(3,7)]+[gain(q=q,s=s,l=l) for s,q,l in [(48,16,0),(56,8,0),(64,16,0),(64,32,0),(48,16,4),(56,8,4),(64,16,4)]]
  arr.append(v)
  print(f'{n[:20]:20s}',*(f'{v:5.2f}' for v in v))
 if arr:
  for f in statistics.mean,statistics.median:print(f'{f.__name__:20s}',*(f'{f(v):5.2f}' for v in zip(*arr)))
