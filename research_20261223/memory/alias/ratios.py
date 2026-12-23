import csv,statistics,sys
from collections import defaultdict
def read(path):
 results=defaultdict(dict); faults=slow=0;duration=0
 for r in csv.DictReader(open(path)):
  k=tuple(int(r[x]) for x in ('batch','prefix','tail','pad','words','trial'))
  results[k][r['mode']]=int(r['cpu'])/int(r['visits'])
  faults+=int(r['minflt'])+int(r['majflt']);slow+=int(r['wall'])>1.10*int(r['cpu'])
  duration+=int(r['wall'])
 print(path,'faults',faults,'preempted',slow,'sec',round(duration*1e-9,2))
 return results
def summarize(path):
 values=read(path);groups=defaultdict(lambda:defaultdict(list));med=statistics.median
 for (*base,amount,i),r in values.items():
  if 'split'in r:groups[tuple(base)][str(amount)+'-S'].append(r['split']/r['common'])
  groups[tuple(base)][str(amount)+'-T'].append(r['flat_table']/r['table'])
 for k,vals in sorted(groups.items()):
  print(*k,*(f'{m} {med(vals[m]):.2f}'for m in sorted(vals,key=lambda s:(int(s[:-2]),s[-1]))))
for f in sys.argv[1:]:summarize(f)
