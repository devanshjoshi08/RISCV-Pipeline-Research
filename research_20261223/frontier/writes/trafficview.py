import csv,sys,statistics
files=['pressure.csv','pressure2.csv']
def rows(p):return list(csv.DictReader(open(p)))
base={(r['name'],r['post'],r['mode']):r for path in files for r in rows(path) if r['ports']=='2' and ((r['entries']=='64' and r['post']=='0') or (r['entries']=='32' and r['post']=='1'))}
phases=[{r['name'] for r in rows(p)} for p in files]
data={}
for r in rows('traffic.csv'):
 n=r['name'];p,c,s=(int(r[k]) for k in ['post','combined','slots']);mode=r['mode']
 if not c and not s and mode!='mask':assert r['cycles']==base[n,str(p),mode]['cycles']
 data[n,p,c,s,mode]=r
for ph in phases:
 arr=[]
 print(' '*20,' occ  merge nomask nodata  full   buf8   b8mask b16raw b16mask postA postM')
 for n in sorted(ph):
  if (n,1,1,16,'dead') not in data: continue
  get=lambda p,c,s,m='full':int(data[n,p,c,s,m]['cycles'])
  occ=int(data[n,0,0,0,'full']['outstanding'])/get(0,0,0)
  ratio=lambda a,b:100*(1-b/a)
  delta=lambda p,c,s,m='mask':ratio(get(p,c,s),get(p,c,s,m))
  line=[occ,ratio(get(0,0,0),get(0,1,0)),delta(0,1,0),delta(0,1,0,'dead'),delta(0,1,0,'old'),ratio(get(0,1,8),get(0,1,0)),delta(0,1,8),ratio(get(0,1,16),get(0,1,0)),delta(0,1,16),delta(1,1,0),delta(1,1,16)]
  arr.append(line)
  print(f'{n[:20]:20s}',*(f'{v:6.2f}' for v in line))
 if arr:
  for fn in statistics.mean,statistics.median:print(f'{fn.__name__:20s}',*(f'{fn(c):6.2f}' for c in zip(*arr)))
