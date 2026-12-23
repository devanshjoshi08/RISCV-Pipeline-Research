import csv,sys
from collections import defaultdict,Counter
rows=list(csv.DictReader(open(sys.argv[1] if sys.argv[1:] else 'ambiguity.csv')))
g=defaultdict(Counter)
keys='loads raw path knownRaw knownPath agree eligible win rawWin pathWin nonzero strictWin bad'.split()
print('role bits',*keys)
for row in rows:
 a,b=map(int,(row['role'],row['bits']))
 g[a,b].update({k:int(row[k]) for k in keys})
for (a,b),r in sorted(g.items()):
 print(a,b,*[r[k] for k in keys])
for row in rows:
 if (row['role'],row['bits'])==('1','12'):
  print(row['name'],*[row[k] for k in keys])
