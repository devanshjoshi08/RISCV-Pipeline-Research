import sys,csv,statistics
from collections import defaultdict
for path in sys.argv[1:]:
 d=defaultdict(list)
 for row in csv.DictReader(open(path)):
  k=tuple(int(row[f])for f in ('batch','prefix','tail','pad','count','mode'))
  d[k].append(row)
 print('batch/prefix/tail/pad/count/mode prepare/cold/warm/destroy (us) fm/fc/fw/fmaj faults')
 for k,g in sorted(d.items()):
  print(*k, *(round(statistics.median(int(row[f])for row in g)/1000,1) for f in ('prepare','cold','warm','destroy')),*(int(statistics.median(int(row[f])for row in g)) for f in ('fmap','fcold','fwarm','fmaj')))
