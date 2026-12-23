import csv,sys
from collections import Counter,defaultdict
for name in sys.argv[1:]:
 d=defaultdict(Counter)
 for row in csv.DictReader(open(name)):
  v={k:int(x)for k,x in row.items()}
  if v['query']<8:continue
  k=tuple(v[f]for f in ('n','m','ef','mb','line','mode','width','reuse','cap'))
  c=d[k];c.update(v);c['nq']+=1
 def total(c,l):return sum(c[tag+str(l)] for tag in ('head','again','tail','adj','tag'))
 print(name,'n m ef mb line mode width re cap | refinements batches forced max active | L1 L2 LLC misses/q | vs strong eager L1/2/3 savings %')
 for k,c in sorted(d.items()):
  ref=d[k[:5]+(1,1,0,0)]
  n=c['nq']
  print(*k,'|',*(f'{c[f]/n:.1f}'for f in ('refine','batches','forced','active')),'|',*(f'{total(c,l)/n:.0f}'for l in (1,2,3)),'|',*(f'{100*(1-total(c,l)/max(1,total(ref,l))):.2f}'for l in (1,2,3)))
