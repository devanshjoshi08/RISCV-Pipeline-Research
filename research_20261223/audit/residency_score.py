from collections import defaultdict,Counter
import csv,sys
g=defaultdict(Counter);p=defaultdict(Counter)
labels='all old valid clean sibling stale same extra pc vc32 vc128 last128 first128 valid128 newValid newSame control withValid withSame withBoth'.split()
for r in csv.DictReader(open(sys.argv[1] if sys.argv[1:] else 'residency.csv')):
 a,k=int(r['intel']),int(r['method']);name=r['name']
 g[a,k].update({z:int(r[z]) for z in 'L2 LLC DRAM old delta'.split()});p[name][k]=int(r['delta']);p[name][-1]=int(r['old'])
print('name: Arm L2 LLC DRAM old delta : x86')
for k,n in enumerate(labels):
 print(n,*[' '.join(str(g[a,k][z]) for z in 'L2 LLC DRAM old delta'.split()) for a in [0,1]])
print('old valid same extra vc32 vc128 last128 first128 valid128 withValid-control')
for n,r in sorted(p.items(),key=lambda kv:kv[1][16]-kv[1][17])[:12]:
 print(n,*[r[k] for k in (-1,2,6,7,9,10,11,12,13)],r[17]-r[16])
