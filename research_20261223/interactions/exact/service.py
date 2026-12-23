from collections import defaultdict, Counter
import csv,sys
for file in sys.argv[1:]:
    rows=defaultdict(Counter);names=[]
    for r in csv.DictReader(open(file)):
        name=r.pop('name')
        if name not in names:names.append(name)
        key=(int(r.pop('stage')),r.pop('key'),int(r.pop('policy')))
        for n in [name,'all']:rows[n,*key].update({k:int(v) for k,v in r.items()})
    def p(x,v):return round(100*v/x['cycles'],3)
    def net(x):return p(x,x['earned']-x['lost']-8*x['breaks'])
    print(file,b'windows',len(names))
    for j in (2,5,17,67):
        x=rows['all',j,'pc',1]
        print(j,x['asked'],x['miss'],x['errors'],p(x,x['covered']),'upper')
        for k in ('pc','load','offset','history','line','addr','pageoff','page'):
            t,x=[rows['all',j,k,i] for i in (0,1)]
            print(k,net(t),net(x),p(x,x['supported']),x['fix'],x['breaks'])
    for n in names:print(n,*(net(rows[n,j,k,1]) for j in (5,17,67) for k in ('load','offset','history')))
