import csv
from collections import Counter,defaultdict
def report(path):
 x=defaultdict(Counter)
 for z in csv.DictReader(open(path+'.csv')):
   key=int(z['taken']),int(z['window'])
   x[key].update({k:int(v)for k,v in z.items()if k!='case'})
 keys='n forward stationary prior arm reach alive clean noload zero single flat live0 nohazard'.split()
 print('taken window',*keys)
 for key in x:
    print(*key,*[x[key][k]for k in keys])
 print('top sites')
 for r in sorted(csv.DictReader(open(path+'_sites.csv')),key=lambda r:-int(r['clean']))[:8]:
    print(*r.values())
if __name__=='__main__':report('gap')
