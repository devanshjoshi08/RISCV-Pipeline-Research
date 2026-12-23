from collections import Counter,defaultdict
import csv
rows=list(csv.DictReader(open('m5_freq.csv')))
g=defaultdict(Counter)
for r in rows:
 a,k=map(int,[r['intel'],r['role']])
 g[a,k].update({i:int(v) for i,v in r.items() if i not in ('name','intel','role')})
 if k==1 and int(r['ex8ready'])>50:print(r['name'],*[r[i] for i in 'both dual8 ex8 ex8late ex8ready ex8reg'.split()])
print('stat Arm-All Arm-split x86-All x86-split')
for name in g[0,0]:
 print(name,*[g[p][name] for p in sorted(g)])
