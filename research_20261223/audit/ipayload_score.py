import csv,sys
from collections import Counter,defaultdict
g=defaultdict(Counter);p=defaultdict(Counter)
cols='visits miss seen broad direct relative next ready timely tDirect tRelative tNext timely128 tExact tNewPage tCold lastTarget near temporal tExtra tExtraDirect tExtraExact'.split()
for r in csv.DictReader(open(sys.argv[1] if sys.argv[1:] else 'ipayload.csv')):
 a,k=map(int,[r['intel'],r['group']]);name=r['name'];s={z:int(r[z]) for z in cols}
 g[a,k].update(s)
 if k!=3:p[name].update(s);g[a,4].update(s)
print('isa group',*cols)
for k,v in sorted(g.items()):
 print(*k,*[v[z] for z in cols])
print('largest timely nonreturn')
for a,v in sorted(p.items(),key=lambda kv:-kv[1]['timely'])[:10]:
 print(a,*[v[z] for z in 'miss direct relative ready timely tDirect tRelative tNext tExtra tExtraDirect tExtraExact'.split()])
