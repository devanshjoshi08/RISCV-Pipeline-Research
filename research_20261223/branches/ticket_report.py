from collections import Counter,defaultdict
import csv
def data(file='ticket_pressure.csv'):
 out=defaultdict(list)
 for r in csv.DictReader(open(file)):
    key=int(r['style']),int(r['width'])
    name=r['case']
    out[key].append((name,Counter({k:int(v) for k,v in r.items() if k not in ('case','model','digest')})))
 return out
def fmt(name,z):
 n=z['n'];print(name,n,z['error'],*[round(z[k]*100/n,3) for k in ('ooo','dirty0','ambiguous','alloc')],*[round(z[f'full{i}']*100/n,3)for i in [0,1,2,3,4,6,8,24]],*[round((z['error']+z[f'full{i}']-z[f'share{i}'])*100/n,3)for i in [0,4]],round(z['occup']/n,2))
if __name__=='__main__':
 print('case N NGerr ooo% dirty0% extra% late% full 0 1 2 3 4 6 8 24 shared_union0 shared_union4 occupancy')
 for key,rows in data().items():
    z=sum((a for name,a in rows),Counter())
    fmt('-'.join(map(str,key)),z)
    if key in ((0,128),(1,128)):
       for name,a in rows:fmt(name,a)
