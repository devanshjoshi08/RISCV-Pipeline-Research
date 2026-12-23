from collections import Counter,defaultdict
import csv,sys
g=defaultdict(Counter);p=defaultdict(Counter)
labels='miss raw ready timely direct exact load loadDirect extra xDirect stride both valid'.split()
times='old dAll dRaw dReady dTimely dDirect dExtra dXDirect dLoad'.split()
for r in csv.DictReader(open(sys.argv[1] if sys.argv[1:] else 'store_pointer.csv')):
 a,k=map(int,[r['intel'],r['level']]);name=r['name'];u={z:int(r[z]) for z in labels};v={z:int(r[z]) for z in times}
 g[a,k].update(u);g[a,0].update(u);p[name].update(u)
 if k==1:g[a,0].update(v);p[name].update(v)
print('isa level',*labels,'|',*times)
for k,r in sorted(g.items()):
 print(*k,*[r[z] for z in labels], *(['|']+[r[z] for z in times] if k[1]==0 else []))
print('large dExtra')
for name,r in sorted(p.items(),key=lambda z:-z[1]['dExtra'])[:9]:
 print(name,*[r[z] for z in 'miss raw timely direct extra xDirect old dRaw dTimely dExtra dXDirect dLoad'.split()])
