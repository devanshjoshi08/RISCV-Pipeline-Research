import csv,sys,statistics as st,math
from collections import defaultdict
g=defaultdict(dict)
for p in sys.argv[1:]:
 for r in csv.DictReader(open(p+'.csv')):
  if int(r['n'])==32:g[r['arm']][(p,int(r['lane']))]=r
with open(sys.argv[1]+'_means.csv','w')as f:
 w=csv.writer(f)
 w.writerow('arm,n,waves,wave_se,reads,changed,med_ms,mean_ms,setup_ms,paired_ar1,paired_ar2,paired_heads,paired_alt,wins_ar1,wins_ar2'.split(','))
 for name,rows in g.items():
  def stats(key):
   a=[float(r[key])for r in rows.values()]
   return st.mean(a),st.stdev(a)/math.sqrt(len(a))if len(a)>1 else 0
  def versus(b):
   d=[float(g[b][j]['ms'])/float(r['ms'])for j,r in rows.items()if j in g[b]]
   return (st.median(d),sum(t>1 for t in d))if d else (0,0)
  a=versus('ar1');b=versus('ar2')
  x=versus('heads-'+('shared'if 'shared'in name else 'heads'))
  z=versus('tree-'+('shared'if 'shared'in name else 'heads'))
  v=[float(r['ms'])/32 for r in rows.values()]
  w.writerow([name,len(v),*stats('waves'),stats('host_reads')[0],stats('changes')[0]/max(stats('corrections')[0],1),st.median(v),st.mean(v),stats('setup')[0],a[0],b[0],x[0],z[0],a[1],b[1]])
