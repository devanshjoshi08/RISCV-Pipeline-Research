import csv,sys
from collections import defaultdict,Counter
for path in sys.argv[1:]:
 data=defaultdict(Counter);names=[]
 for r in csv.DictReader(open(path)):
    n,k=r.pop("name"),r.pop("key")
    if n not in names:names.append(n)
    for name in [n,'all']:data[name,k].update({j:int(v) for j,v in r.items()})
 print(path,len(names))
 for n,k in sorted(data):
    if n=='all':
        x=data[n,k]
        print(k,x['cond'],x['miss'],round(x['miss']/(len(names)*2000),4),round(100*x['cost']/data[n,'base']['cost'],3))
 keys='base repeat pair share transfer cross bounds ordered union'.split()
 print(*keys)
 for n in names:print(n,*(data[n,k]['miss'] for k in keys))
