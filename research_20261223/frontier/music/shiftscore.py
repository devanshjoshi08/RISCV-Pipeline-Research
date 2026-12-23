import csv,statistics as st,sys,math
from collections import defaultdict
groups=defaultdict(dict)
for path in sys.argv[1:]:
 with open(path+'.csv')as f:
  for x in csv.DictReader(f):
   if int(x['lane'])>=0:
    groups[x['policy']][(path,x['lane'])]=x
with open(sys.argv[1]+'_means.csv','w')as f:
 out=csv.writer(f)
 out.writerow('policy,n,waves,ms_median,ms_mean,setup_ms,cpu_ms,change,edited,leaf_count,vs_ar2,vs_tree,paired_se'.split(','))
 for key,rows in groups.items():
  def mean(field):return st.mean(float(x[field])for x in rows.values())
  def rate(a,b):return mean(a)/mean(b)if mean(b)else ''
  def pair(policy,field):return [float(rows[r][field])-float(groups[policy][r][field])for r in rows if r in groups[policy]]
  reference='tree-shared'if 'shared'in key else 'tree-heads'
  delta=pair(reference,'waves')
  times=[float(x['ms'])/int(x['n'])for x in rows.values()]
  ar=pair('ar2','ms')
  out.writerow([key,len(rows),mean('waves'),st.median(times),st.mean(times),mean('setup'),mean('cpu'),rate('changed','corrections'),rate('edits','suffix'),mean('leaves'),st.median(ar)/32 if ar else '',st.mean(delta)if delta else '',st.stdev(delta)/math.sqrt(len(delta))if len(delta)>1 else ''])
