import sys,csv,statistics as st
from collections import defaultdict
groups=defaultdict(list)
with open('carry.csv')as f:
 for r in csv.DictReader(f):
  if r['n']=='32':groups[(r['style'],r['mode'],r['width'])].append(r)
with open('carry_means.csv','w') as f:
 out=csv.writer(f)
 out.writerow(['policy','mode','w','n','median_ms','mean_ms','waves','first_agree','mean_cpu_ms'])
 for k,rs in sorted(groups.items()):
  times=[float(r['ms'])/32 for r in rs]
  def val(key):return sum(float(r[key])for r in rs)
  out.writerow([*k,len(rs),st.median(times),st.mean(times),val('waves')/len(rs),val('matched')/max(1,val('old')),val('cpu_ms')/len(rs)])
