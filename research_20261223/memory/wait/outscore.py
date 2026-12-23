from collections import defaultdict
import csv,sys,statistics
for name in sys.argv[1:]:
   probes=defaultdict(dict);check=defaultdict(set)
   for line in csv.DictReader(open(name)):
      x={k:int(v)for k,v in line.items()}
      key=x['width'],x['depth'],x['init'],x['hits']
      probes[key+(x['route'],)][x['rep']]=x['dt']/x['n']
      check[key+(x['rep'],)].add((x['seed'],x['count'],x['result']))
   assert max(map(len,check.values()))==1
   print('file',name)
   for key in sorted(set(k[:-1]for k in probes)):
      vs=[probes[key+(route,)]for route in range(3)];assert all(len(v)==13 for v in vs)
      q=statistics.quantiles([vs[1][i]/vs[2][i]for i in vs[1]],n=4)
      print(*key,*[f'{x:.3f}'for x in [*(statistics.median(v.values()) for v in vs),*q]])
