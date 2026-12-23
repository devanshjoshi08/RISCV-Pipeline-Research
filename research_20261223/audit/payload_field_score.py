from collections import defaultdict,Counter
import csv
g=defaultdict(Counter);p=defaultdict(Counter)
names='payload direct near possible stride residual strict resDir resRecent resCold strictDir strictField addr union noNear noPossible'.split()
for r in csv.DictReader(open('payload_field.csv')):
 name,a,k=r['name'],int(r['intel']),int(r['method']);values={z:int(r[z]) for z in 'L2 LLC DRAM old delta'.split()}
 g[a,k].update(values);p[name][k]=values['delta'];p[name][-1]=values['old']
for a in [0,1]:
 print('ISA',a)
 for k,n in enumerate(names):
  r=g[a,k];print(n,*[r[z] for z in 'L2 LLC DRAM old delta'.split()])
 print('conditional delta',g[a,13]['delta']-g[a,12]['delta'])
print('name old payload direct residual strict addr union conditional')
for n,pv in sorted(p.items(),key=lambda kv:kv[1][12]-kv[1][13])[:14]:
 print(n,*[pv[k] for k in [-1,0,1,5,6,12,13]],pv[13]-pv[12])
