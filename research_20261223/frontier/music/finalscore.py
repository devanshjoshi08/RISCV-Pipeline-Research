import sys,csv,statistics as st
from collections import defaultdict
def score(path):
 grouped=defaultdict(list)
 with open(path+'.csv') as f:
  reader=csv.DictReader(f)
  if path=='latency':
   keys=['bits','mode','k','width'];cols=['waves','proposed','accepted','catchups','attempts','cpu_ms']
   def time(r):return float(r['total_ms'])/int(r['emitted'])
  else:
   keys=['mode','k','limit'];cols=['waves','regular','regular_misses','proposals','lag_slots','stale','stale_accept','global_proposals','cpu_ms']
   def time(r):return float(r['ms'])/int(r['n'])
  for r in reader:grouped[tuple(int(r[k])for k in keys)].append(r)
 with open(path+'_means.csv','w')as f:
  out=csv.writer(f)
  out.writerow([*keys,'trials','median_ms','mean_ms',*cols,'change','p_stale','stale_delta'])
  for k,rs in sorted(grouped.items()):
   ts=[time(r)for r in rs]
   def ratio(k,j):
    den=sum(int(r[j])for r in rs)
    return sum(int(r[k])for r in rs)/den if den else None
   metrics=[]
   if path!='latency':
    metrics=[ratio('regular_changes','regular_misses'),ratio('stale_accept','stale')]
    no=sum(int(r['stale'])-int(r['stale_accept'])for r in rs)
    metrics.append(sum(int(r['stale_changes'])for r in rs)/no if no else None)
   out.writerow([*k,len(rs),st.median(ts),st.mean(ts),*[st.mean(float(r[c])for r in rs)for c in cols],*metrics])
if __name__=='__main__':
 for path in sys.argv[1:]:score(path)
