from collections import defaultdict
from statistics import median
import csv,sys
labels='base ack_near_p ack_adj_p ack_near_r ack_adj_r ready_near_p ready_adj_p combined ak2 ak8 ak32 rd8 both8 both16 none none8'.split()
def parse(path):
 stats=defaultdict(dict);times=set()
 for r in csv.DictReader(open(path)):
    k,n,t=map(int,(r['kind'],r['adds'],r['trial']))
    assert n not in stats[k,t];stats[k,t][n]=float(r['ns']);times.add(t)
 waits=sorted(stats[0,0]);print(path,*waits)
 with open(path.removesuffix('.csv')+'_summary.csv','w')as f:
   out=csv.writer(f);out.writerow(['kind','runs','transition_ns','positive_20ns',*[f'med_{n}'for n in waits]])
   for k,label in enumerate(labels):
      data=[stats[k,t]for t in times]
      assert all(sorted(r)==waits for r in data)
      d=[median(r[n]for n in (72,80))-median(r[n]for n in (32,48))for r in data]
      ratios=[median(r[n]for r in data)for n in waits]
      out.writerow([label,len(data),round(median(d),4),sum(z>20 for z in d),*[round(q,4)for q in ratios]])
      print(label,round(median(d)),sum(z>20 for z in d),'|',*[round(z)for z in ratios])
for p in sys.argv[1:]or ['m5ack.csv']:parse(p)

