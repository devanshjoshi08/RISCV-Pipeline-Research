from collections import defaultdict
from statistics import median as med
import sys,csv
a=defaultdict(dict)
for f in sys.argv[1:]:
 for r in csv.DictReader(open(f)):
    if int(r['wait'])>32 or r['stamp']=='1':continue
    u=tuple(r[k]for k in ('poll','lag','op'))
    a[u][f,r['trial'],r['wait'],int(r['mask'])]=float(r['ns'])
for p,d,op in [(480,240,'read'),(480,240,'L1'),(480,240,'L2'),(480,240,'own'),(480,144,'read'),(0,216,'own'),(0,216,'L1')]:
 z=a[str(p),str(d),op]
 print('A,B,C',p,d,op)
 for m in [1,17,51,23,254,255]:
  values=[(v-z[f,t,w,0])*8/m.bit_count() for (f,t,w,l),v in z.items()if l==m]
  print(m,'per pulse',round(med(values),2),len(values),sum(i>0 for i in values))
