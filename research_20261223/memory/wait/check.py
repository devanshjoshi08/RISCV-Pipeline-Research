from collections import defaultdict
import csv,sys,statistics
raw=list(csv.DictReader(open(sys.argv[1])))
g=defaultdict(dict)
probe=defaultdict(set);ident=defaultdict(set)
for row in raw:
    r={k:int(v) for k,v in row.items()}
    d=r['delta'];h=r['hits'];m=r['mask'];variant=r['variant'];j=variant%5;length=1 if variant<5 else 5
    g[length,h,d,m,j][r['rep']]=r['ns']/r['n']
    probe[length,h,d,r['rep']].add((r['initial'],r['aliases'],r['result']))
    if not d&0xffffffff:ident[length,h,r['rep']].add((r['initial'],r['aliases']))
assert max(map(len,probe.values()))==max(map(len,ident.values()))==1
print('length h delta mask direct early late indexEarly indexLate pair25 pair50 pair75 index25 index50 index75')
for l,h,d,m in sorted(set((l,h,d,m) for l,h,d,m,j in g)):
    gs=[g[l,h,d,m,j] for j in range(5)]
    assert all(len(v)==11 for v in gs)
    med=[statistics.median(v.values())for v in gs]
    q=[statistics.quantiles([a[k]/b[k] for k in a],n=4) for a,b in (gs[1:3],gs[3:5])]
    print(l,h,d,m,*[f'{a:.3f}' for a in med+q[0]+q[1]])
