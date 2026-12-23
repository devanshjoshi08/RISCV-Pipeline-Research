import csv,sys
from statistics import median as m
from collections import defaultdict
def report(path):
 v=defaultdict(list);chk=defaultdict(set);pause=0;total=0
 for row in csv.DictReader(open(path)):
  r={k:int(x) for k,x in row.items()}
  n=r['items'];t=r['ns'];total+=t
  if min(r['cpu1'],r['cpu2'])<.90*t:pause+=1
  chk[r['gap'],n].add(r['digest'])
  k=r['gap'],r['defer'],r['back'],r['marker'];v[k].append([t/n,r['spin1']/n,r['spin2']/n])
 print(path,round(total/10**9,2),'s pause',pause)
 assert all(len(x)==1 for x in chk.values())
 print('gap defer back | same-line (+0) adjacent (+1) separate (+8) | ratios 0/8 0/1 | p10 p90')
 for k in sorted({k[:-1]for k in v}):
  assert len(v[k+(0,)])==len(v[k+(8,)])
  stats=[[m(xs) for xs in zip(*v[k+(i,)])] for i in (0,1,8)]
  a,b,c=[s[0] for s in stats]
  rr=lambda i: m(x[0]/y[0]for x,y in zip(v[k+(0,)],v[k+(i,)]))
  print(*k,'|',' '.join(f'{x[0]:.1f}({x[1]:.0f}/{x[2]:.0f})' for x in stats),'|',round(rr(8),3),round(rr(1),3),'|',*[round(sorted(t[0]for t in v[k+(i,)])[j],1) for i in (0,8) for j in (1,-2)])
for arg in sys.argv[1:]:report(arg)
