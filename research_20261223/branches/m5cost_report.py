from collections import defaultdict
from statistics import median
import csv,sys
def parse(fn):
 data=defaultdict(dict);trials=set();amounts=set()
 for row in csv.DictReader(open(fn)):
    m,n,t,j=(int(row[k])for k in ('kind','adds','trial','offset'))
    q=data[m,n,t]
    assert j not in q;q[j]=float(row['ns']);trials.add(t);amounts.add(n)
 def tm(m,n,t,split):
    q=data[m,n,t]
    assert len(q)==4
    return median(q[j]for j in ((8,72)if split else (40,104)))
 names=['add','nop','pad','mul','parallel']
 with open(fn.removesuffix('.csv')+'_summary.csv','w')as f:
   w=csv.writer(f);w.writerow('style len high_ns high_extra_ns delayQ_ns delayQ_delta_ns delayX_ns delayX_delta_ns'.split())
   print('length',*sorted(amounts))
   for j,k in enumerate(names):
      a=[]
      for n in sorted(amounts):
         m=j*3
         v=[]
         for t in trials:
             c=tm(m,n,t,0)
             v.append([c,tm(m,n,t,1)-c,tm(m+1,n,t,0),tm(m+1,n,t,0)-tm(m+1,0,t,0),tm(m+2,n,t,0),tm(m+2,n,t,0)-tm(m+2,0,t,0)])
         z=[round(median(q),3)for q in zip(*v)]
         a.append(z);w.writerow([k,n,*z])
      for idx,label in [(1,'split'),(3,'Qdelta'),(5,'Xdelta')]:
         print(k,label,*[round(v[idx])for v in a])
for fn in sys.argv[1:]or ['m5cost.csv']:parse(fn)
