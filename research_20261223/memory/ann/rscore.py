import sys,csv
from collections import Counter,defaultdict
for path in sys.argv[1:]:
 d=defaultdict(Counter)
 for r in csv.DictReader(open(path)):
   row={k:int(x)for k,x in r.items()}
   key=tuple(row[k]for k in ('ef','slots','mode','probe','highfirst'))
   d[key].update(row);d[key]['nq']+=1
 print(path,'ef slots | best single eager deferred rounds(lines)@probe/order')
 for k in sorted({k[:2]for k in d}):
   a=[]
   for mode in [0,1,2]:
      def bestitem(row):
         key,c=row
         return c['rounds']/c['nq'],c['lines']/c['nq'],key[-2],key[-1],c['peak']/c['nq']
      b=min(bestitem(item) for item in d.items()if item[0][:3]==k+(mode,))
      a.append(f'{b[0]:.1f}({b[1]:.0f})@{b[2]}{b[3]}p{b[4]:.0f}')
   print(*k,*a)
