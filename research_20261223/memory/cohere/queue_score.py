import sys,csv
from statistics import median as m
from collections import defaultdict
for path in sys.argv[1:]:
 d=defaultdict(dict);total=bad=0
 for row in csv.DictReader(open(path)):
  k=tuple(int(row[x])for x in ('stride','cap','offset','mode'))
  d[k][int(row['trial'])]=int(row['ns'])/int(row['items'])
  total+=int(row['ns'])*1e-9;bad+=int(row['ns'])>1.1*min(int(row['cpu1']),int(row['cpu2']))
 print(path,'time',round(total,3),'pause',bad)
 print('stride cap off | auto PRFUM63 scalar PRFUM0 | paired auto/hint sham/hint')
 for k in sorted({k[:3]for k in d}):
  a={i:d[k+(i,)] for i in range(4)}
  print(*k,'|',*(f'{m(x.values()):.1f}'for x in a.values()),'|',*(f'{m(a[v][j]/a[1][j]for j in a[1]):.3f}'for v in [0,3]))
