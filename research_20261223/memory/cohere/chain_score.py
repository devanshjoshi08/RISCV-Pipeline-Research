import sys,csv
from statistics import median as m
from collections import defaultdict
for path in sys.argv[1:]:
 d=defaultdict(dict);total=bad=0
 for row in csv.DictReader(open(path)):
  k=tuple(int(row[x])for x in ('kib','offset','mode'))
  d[k][int(row['trial'])]=int(row['cpu'])/int(row['count'])
  total+=int(row['wall'])*1e-9;bad+=int(row['wall'])>1.1*int(row['cpu'])
 print(path,'time',round(total,3),'pause',bad)
 print('KiB off | twoX LDPx LDRq pre8 pre0 post8 prfmKeep prfmStream | paired LDRq/pre8')
 for k in sorted({k[:2]for k in d}):
  a={i:d[k+(i,)] for i in range(8)}
  print(*k,'|',*(f'{m(x.values()):.2f}'for x in a.values()),'|',f'{m(a[2][j]/a[3][j]for j in a[2]):.3f}')
