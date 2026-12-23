from statistics import median
import csv,sys
from collections import defaultdict
names=['low','high','p_high','p_low','delayed','after']
def report(filename):
 data=defaultdict(lambda:defaultdict(dict));runs=set()
 for r in csv.DictReader(open(filename)):
   k,n,t,j=[int(r[key]) for key in ('kind','adds','trial','offset')]
   assert j not in data[k,n][t];data[k,n][t][j]=float(r['ns']);runs.add(t)
 def split(k,n,t):return median(data[k,n][t][j]for j in (8,72))
 def ctrl(k,n,t):return median(data[k,n][t][j]for j in (40,104))
 def penalty(k,n,t):return split(k,n,t)-ctrl(k,n,t)
 with open(filename.removesuffix('.csv')+'_summary.csv','w')as f:
    w=csv.writer(f);w.writerow('kind adds control_ns split_ns excess_ns assist_ns samebyte_10pct ns_calibration'.split())
    for k,n in sorted(data):
       assert set(data[k,n])==runs and all(len(r)==4 for r in data[k,n].values())
       assists=lambda t:split({1:0,2:3}.get(k,k),n,t)-split(k,n,t)
       v=[names[k],n,median(ctrl(k,n,t)for t in runs),median(split(k,n,t)for t in runs),median(penalty(k,n,t)for t in runs),median(assists(t)for t in runs),sum(split(k,n,t)>1.1*ctrl(k,n,t)for t in runs),median(ctrl(4,n,t)-ctrl(4,0,t)for t in runs)]
       w.writerow([round(x,4)if type(x) is float else x for x in v])
 for k in range(6):
    values=[n for i,n in sorted(data)if i==k]
    print(names[k],'controlled',*[round(median(ctrl(k,n,t)for t in runs),1)for n in values])
    print(names[k],'extra',*[round(median(penalty(k,n,t)for t in runs),1)for n in values])
for path in sys.argv[1:]or ['m5trail.csv']:report(path)
