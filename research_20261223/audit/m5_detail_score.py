import csv
from collections import defaultdict
from statistics import median
g=defaultdict(list)
for row in csv.reader(open('m5_detail.csv')):
 if row[0]!='detail':continue
 key=tuple(row[1:5])
 g[key].append([int(x) for x in row[5:]])
print('trace firstPC secondPC loadPC count b1 b2 loadBase width1 width2 widthLoad dist1 dist2 gap simple1 simple2 scalar then nin/nout/writeback/offset/out0/in1 *3')
for k,v in sorted(g.items(),key=lambda kv:-len(kv[1]))[:9]:
 print(*k,len(v),*[int(median(x)) for x in zip(*v)])
