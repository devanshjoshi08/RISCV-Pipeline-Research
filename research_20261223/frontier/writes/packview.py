import csv,statistics,sys
data={}
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'packs.csv')):
 data[r['name'],r['mode'],int(r['entries']),int(r['shift']),int(r['depth']),int(r['retry'])]=r
for r in csv.DictReader(open('chronology.csv')):
 n=r['name'];l=int(r['shift']);m=r['mode']
 if m=='join' and r['entries']=='64' and (n,m,64,l,2,0) in data and data[n,m,64,l,2,0]['slots']==r['slots']:
  assert data[n,m,64,l,2,0]['cycles']==r['cycles']
for fn in ('pressure.csv','pressure2.csv'):
 base={r['name']:int(r['cycles']) for r in csv.DictReader(open(fn)) if r['entries']=='64' and r['post']=='0' and r['ports']=='2' and r['mode']=='full'}
 for width in (16,32):
  l=width.bit_length()-1
  print(f'{width}B',' '*15,' Q+4    Q+8   Q+16  Q+32   K2   K2r4   K3   K3r4   K4   K4r4   W8   ORD  EARLY  POST   BIG%')
  arr=[]
  for n,b in base.items():
   if (n,'post',64,l,4,4) not in data:continue
   def gain(m='join',q=64,d=4,r=4):
    c=data[n,m,q,l if m!='full' else 0,d if m!='full' else 0,r if m!='full' else 0]
    return 100*(1-int(c['cycles'])/int(data[n,'full',64,0,0,0]['cycles']))
   v=[gain('full',q=q) for q in (68,72,80,96)]+[gain(d=d,r=r) for d in (2,3,4) for r in (0,4)]+[gain(m) for m in ('equal8','ordered','fresh','post')]
   y=data[n,'join',64,l,4,4];v.append(100*int(y['appended'])/max(1,int(y['paired'])))
   arr.append(v)
   print(f'{n[:20]:20s}',*(f'{v:5.2f}' for v in v))
  if arr:
   for f in statistics.mean,statistics.median:print(f'{f.__name__:20s}',*(f'{f(v):5.2f}' for v in zip(*arr)))
