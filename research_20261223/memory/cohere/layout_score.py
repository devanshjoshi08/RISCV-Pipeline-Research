import csv,sys,statistics
from collections import defaultdict
med=statistics.median
for name in sys.argv[1:]:
 d=defaultdict(list);total=pause=0
 for r in csv.DictReader(open(name)):
  t=int(r['ns']);n=int(r['items'])
  k=tuple(int(r[x])for x in ('marker','read','off','kind'))
  d[k].append(t/n)
  total+=t;pause+=min(int(r['cpu1']),int(r['cpu2']))<.90*t
 print(name,'seconds',round(total*1e-9,2),'pause',pause)
 for mark in sorted({k[0]for k in d}):
  offsets=sorted({k[2]for k in d if k[0]==mark})
  print('mark',mark,'reader','|',*(f'{x:4d}'for x in offsets))
  for load in sorted({k[1]for k in d}):
   for i,label in enumerate(('strX','stpX','strQ','stpQ')):
    print(f'{load:5d} {label:>7s} |',*(f'{med(d[mark,load,o,i]):4.0f}'for o in offsets))
