import csv,sys
from collections import Counter
def report(path):
 rows=[{k:int(v) for k,v in r.items() if k!='case'} for r in csv.DictReader(open(path))]
 print(path)
 print('group frames delay reserve N outoforder(%) M cold/exec(%) missHit(%) missMerge(%) avgAll avgM avgM−1 avgM−2 peakQ maxM95 maxM99 ordered(%) ordered1(%)')
 for k in (8,16):
  for l in (0,1,2,4,8):
   for d in (2,4):
    for p in (-1,0):
      x=[r for r in rows if (r['K'],r['cap'],r['delay'],r['phase'])==(k,l,d,p)]
      if not x:continue
      c=sum(map(Counter,x),Counter());m=c['bad_n'];n=c['all_n']
      print(k,l,d,p,n,round(100*c['outoforder']/n,2),m,round(100*c['all_read']/n,2),*[round(100*c['bad_'+z]/m,2) for z in ('hit','merge')],round(c['all_wait']/n,3),*[round(c['bad_'+z]/m,3) for z in ('wait','wait1','wait2')],*[max(r[z] for r in x) for z in ('queue','bad_p95','bad_p99')],*[round(100*c['bad_'+z]/m,2) for z in ('prior','head')])
if __name__=='__main__':
 for p in sys.argv[1:] or ['resolution.csv']:report(p)
