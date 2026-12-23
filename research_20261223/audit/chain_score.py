from collections import defaultdict,Counter
import csv,sys
g=defaultdict(Counter);p=defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1] if sys.argv[1:] else 'chain.csv')):
 a,k=r['name'],int(r['mode']);v={i:int(x) for i,x in r.items() if i not in ('name','mode')}
 g[k].update(v);p[a][k]=v['cycles']
print('mode cycles benefit_over_direct improved fast absorbed eligible')
for k,r in sorted(g.items()):
 print(k,r['cycles'],g[3]['cycles']-r['cycles'],*[r[z] for z in 'improved baseFast absorbed eligible'.split()])
print(*[(z,g[1][z]) for z in 'identity add mask shift addreg other'.split()])
for name,r in sorted(p.items(),key=lambda kv:kv[1][10]-kv[1][3]):
 print(name,r[3],*[r[3]-r[k] for k in (4,5,6,7,8,9,10,11)])
