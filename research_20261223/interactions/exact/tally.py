from collections import Counter,defaultdict
import csv,sys
for f in sys.argv[1:]:
 d=defaultdict(Counter)
 for r in csv.DictReader(open(f)):
    name=r.pop('name');k=int(r.pop('label'));b=int(r.pop('ready'));r={k:int(v) for k,v in r.items()}
    for a in ('all',name):
        d[a,k,b].update(r);d[a,-1,b].update(r)
 print(f)
 for a,k,b in sorted(d):
    if a=='all':print(k,b,*d[a,k,b].values())
 names=sorted(set(a for a,k,b in d)-{'all'})
 print('ready',sum(d['all',k,1]['fix']-d['all',k,1]['breaks'] for k in range(3))/(2000*len(names)))
 for a in sorted(names,key=lambda a:-d[a,-1,1]['fix'])[:8]:
    print(a,d[a,0,1]['errors'],*[d[a,k,1]['fix'] for k in range(3)],d[a,-1,1]['breaks'])
