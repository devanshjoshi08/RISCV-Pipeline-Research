import csv,statistics as st,math,sys
from collections import defaultdict
def score(panel):
 d=defaultdict(dict)
 with open(panel+'.csv')as f:
  for r in csv.DictReader(f):
   if r['n']=='32':d[r['arm']][int(r['lane'])]=r
 names=sorted(d);lanes=sorted(d['joint'])
 with open(panel+'_means.csv','w')as f:
  out=csv.writer(f)
  out.writerow('arm,n,calls,calls_se,setup,reads,median_ms,mean_ms,joint_saving_calls,joint_call_se,speed,lo,hi,joint_wins'.split(','))
  for name in names:
   def get(key):return [float(d[name][i][key])for i in lanes]
   def se(a):return st.stdev(a)/math.sqrt(len(a))
   w=get('waves')
   times=[t/32 for t in get('ms')]
   ratios=[math.log(float(d[name][i]['ms'])/float(d['joint'][i]['ms']))for i in lanes]
   delta=[float(d[name][i]['waves'])-float(d['joint'][i]['waves'])for i in lanes]
   assert len(ratios)==8
   m=st.mean(ratios)
   err=2.365*se(ratios)
   out.writerow([name,len(w),st.mean(w),se(w),st.mean(get('setup')),st.mean(get('host_reads')),st.median(times),st.mean(times),st.mean(delta),se(delta),math.exp(m),math.exp(m-err),math.exp(m+err),sum(z>0 for z in ratios)])
for panel in sys.argv[1:]:score(panel)
