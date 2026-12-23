from statistics import median as m
from collections import defaultdict
import csv,sys
def run(path):
 vals=defaultdict(dict);total=bad=0
 for row in csv.DictReader(open(path)):
  t=int(row['ns']);total+=t;bad+=min(int(row['cpu1']),int(row['cpu2']))<.9*t
  k=tuple(int(row[x])for x in ('ack','kind','read','off','marker'))
  vals[k][int(row['trial'])]=t/int(row['items'])
 print(path,'seconds',round(total*1e-9,3),'paused',bad)
 ks=sorted({k[:3]for k in vals})
 offs=sorted({k[3]for k in vals});marks=sorted({k[4]for k in vals})
 if len(marks)==1:
  print('ack kind reader |',*offs,'| median paired ratios (8,72) vs 0; 8 vs 24,40,56')
  for k in ks:
   d={o:vals[k+(o,marks[0])] for o in offs}
   print(*k,'|',*(f'{m(d[o].values()):4.0f}'for o in offs),'|',*(f'{m(d[o][t]/d[0][t]for t in d[o]):.2f}'for o in (8,72)),f'{m(d[8][t]/m(d[j][t] for j in (24,40,56))for t in d[8]):.2f}')
 else:
  print('ack kind reader off |',*(f'{x:4d}'for x in marks))
  for k in ks:
   for off in offs:print(*k,off,'|',*(f'{m(vals[k+(off,x)].values()):4.0f}'for x in marks))
for path in sys.argv[1:]:run(path)
