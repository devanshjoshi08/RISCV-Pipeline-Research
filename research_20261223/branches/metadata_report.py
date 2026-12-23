import csv
from collections import Counter
def load(src='metadata.csv'):
 for row in csv.DictReader(open(src)):
   name=row['trace'];z=Counter({k:int(v) for k,v in row.items()if k not in ('trace','model','digest')})
   yield name,z
def fmt(name,z):
 n=z['total'];print(name,z['fixed'],z['delay'],n,z['miss'],z['replayed'],*[round(100*z[k]/n,2)for k in ('replayed','stale','ambiguous','late','overlap')],round(100*(z['replayed']+z['miss']-z['overlap'])/n,2))
if __name__=='__main__':
 rows=list(load())
 print('case fixed lag N miss full full% dirty% weak_pair% alloc% shared% union%')
 for fixed,delay in [(0,64),(1,64),(1,256)]:
   b=[(name,z)for name,z in rows if z['fixed']==fixed and z['delay']==delay]
   if not fixed:
      for name,z in b:fmt(name,z)
   t=sum((z for _,z in b),Counter());t['fixed']=fixed;t['delay']=delay
   fmt('total',t)
