import csv,sys,statistics as st
from collections import defaultdict
out=csv.writer(sys.stdout)
out.writerow('heads,top,slots,n,zero_any,independent,joint_mc,delta_pp,se_pp,forced_q,forced_p,ceiling'.split(','))
for h in [8,9]:
 for k in [0,50]:
  with open(f'overlap_{h}_{k}.csv')as f:allrows=list(csv.DictReader(f))
  for label in ['all','first','not_first']:
   rows=[r for r in allrows if label=='all'or(label=='first')==(r['slot']=='0')]
   def mean(key):return st.mean(float(r[key])for r in rows)
   d=defaultdict(list)
   for r in rows:d[r['lane']].append(float(r['joint_mc'])-float(r['independent']))
   std=st.stdev(st.mean(g)for g in d.values())/len(d)**.5
   out.writerow([h,k,label,len(rows),st.mean(r['zero']!='0'for r in rows),mean('independent'),mean('joint_mc'),100*(mean('joint_mc')-mean('independent')),100*std,1-mean('shared_q'),1-mean('shared_p'),mean('ceiling')])
