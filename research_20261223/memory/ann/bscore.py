import sys,csv
from collections import Counter,defaultdict
for path in sys.argv[1:]:
 d=defaultdict(Counter)
 for row in csv.DictReader(open(path)):
  v={f:int(x)for f,x in row.items()}
  k=tuple(v[x]for x in ('ef','rank','slots','lazy','grain'))
  d[k].update(v);d[k]['q']+=1
 print(path,'ef rank slots | lowest rounds(lines)@grain, lowest lines(rounds)@grain')
 for k in sorted({key[:3]for key in d}):
  results=[]
  for m in (0,1):
    items=[(v['rounds']/v['q'],v['lines']/v['q'],key[4])for key,v in d.items()if key[:4]==k+(m,)]
    best=min(items);few=min(items,key=lambda x:x[1])
    results.append(f"{best[0]:.1f}({best[1]:.0f})@{best[2]} {few[1]:.1f}({few[0]:.1f})@{few[2]}")
  print(*k,'|',*results)
