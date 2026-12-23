import sys,csv,statistics
from collections import defaultdict
def report(path):
 rows=list(csv.DictReader(open(path)))
 times=defaultdict(dict)
 print(path,len(rows),'faults',sum(int(x['minflt'])for x in rows),sum(int(x['majflt'])for x in rows),'preempt',sum(int(x['wall'])>int(x['cpu'])*1.1 for x in rows))
 for r in rows:
  k=tuple(int(r[a]) for a in ['batch','prefix','tail','pad','words'])
  d=times[k].setdefault(r['mode'],{})
  d[r['trial']]=int(r['cpu'])/int(r['visits'])
 print("n p q pad words flat split common table flat_table split/common flat/table")
 for k in sorted(times):
  t=times[k]
  m={mode:statistics.median(x.values())for mode,x in t.items()}
  print(*k,*(round(m[mode],3) for mode in ['flat','split','common','table','flat_table']),round(m['split']/m['common'],3),round(m['flat']/m['table'],3))
if __name__=='__main__':
 for path in sys.argv[1:]:report(path)
