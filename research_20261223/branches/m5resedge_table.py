from collections import defaultdict
from statistics import median
import csv,sys
labels='base pst_ack pld_ack write_same write_adj write_far read_ack acq_ack pst_far pst_data swap add dmb seqcst refl_ack pld_data'.split()
def parse(path):
 stats=defaultdict(dict);times=set()
 for r in csv.DictReader(open(path)):
    k,n,t=map(int,(r['kind'],r['adds'],r['trial']))
    assert n not in stats[k,t];stats[k,t][n]=float(r['ns']);times.add(t)
 waits=sorted(stats[16,0]);print(path,*waits)
 with open(path.removesuffix('.csv')+'_summary.csv','w')as f:
   out=csv.writer(f);out.writerow(['coupling','kind','runs','early_cost','higher_cost','saves_over_20ns','left_to_right_delta',*[f'med_{n}'for n in waits]])
   for k in [16,21,24]:
      b=k//16*16
      label=labels[k%16]
      lower=[0,32,48]
      upper=[72,80,96,128]if not b else [192,208,224]
      data=[stats[k,t]for t in times]
      assert all(sorted(r)==waits for r in data)
      def changes(zone):
         return [median(stats[k,t][n]-stats[b,t][n] for n in zone)for t in times]
      e=median(changes(lower));a=changes(upper);z=median(a)
      ratios=[median(r[n]for r in data)for n in waits]
      diff=median(median(r[n]for n in upper)-median(r[n]for n in lower)for r in data)
      out.writerow(['empty'if b else 'remote',label,len(data),round(e,3),round(z,3),sum(u<-20 for u in a),round(diff,3),*[round(q,4)for q in ratios]])
      print(k,label,round(e),round(z),sum(u<-20 for u in a),round(diff),'|',*[round(q)for q in ratios])
for p in sys.argv[1:]or ['m5reserve.csv']:parse(p)

