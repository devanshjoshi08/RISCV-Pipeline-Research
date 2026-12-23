import csv,sys,collections,statistics
from pathlib import Path
def load(files):
 result={}
 for f in files:
    ds=Path(f).stem.split('-',2)[2]
    for r in csv.DictReader(open(f)):
       k=(ds,r.pop('case'),int(r.pop('group')))
       m=r.pop('mode')
       z=collections.Counter({x:int(y) for x,y in r.items()})
       assert z['taken']-z['gain']+z['cost']==z['miss']
       result.setdefault(k,{})[m]=z
    if '-IC' in str(f):continue
    first={r['case']:r for r in csv.DictReader(open(f'startup-A-{ds}.csv')) if r['bucket']=='0'}
    for name,row in first.items():
       if (ds,name,0) not in result:continue
       x=result[ds,name,0]['nt']
       assert (x['total'],x['miss'])==(int(row['total']),int(row['newtarget'])),(ds,name,x,row)
 return result
def report(rows):
 for ds in sorted({k[0] for k in rows}):
   for g in range(4):
      r=[x for k,x in rows.items() if k[0]==ds and k[2]==g]
      if not r:continue
      print(ds,g,len(r),'n',sum(x['nt']['total'] for x in r),'base',sum(x['nt']['miss'] for x in r),' '.join('%s:%+d'%(m,sum(x['nt']['miss']-x[m]['miss'] for x in r)) for m in r[0] if m!='nt'))
def top(rows):
 q=[]
 for (ds,name,g),x in rows.items():
   if g>0:continue
   y=x['all']
   q.append((x['nt']['miss']-y['miss'],ds,name,y['miss'],x['addr']['miss']-y['miss'],x['len']['miss']-y['miss'],y['gain'],y['cost']))
 for r in sorted(q,reverse=True):print(*r)
if __name__=='__main__':
 rows=load(sys.argv[1:]);report(rows);top(rows)
