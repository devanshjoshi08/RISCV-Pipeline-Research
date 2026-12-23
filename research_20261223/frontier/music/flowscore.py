import sys,csv,statistics as st,math
from collections import defaultdict
sets=defaultdict(dict)
with open(sys.argv[1]+'.csv')as f:
 for r in csv.DictReader(f):sets[r['arm']][r['id']]=r
base=sets['tree']
with open(sys.argv[1]+'_means.csv','w')as f:
 out=csv.writer(f);out.writerow(['arm','n','hamming','energy','ind','joint','bc','mean_us','paired_joint','lane_se','paired_hamming','hamming_se'])
 for key,v in sets.items():
  if not v:continue
  assert v.keys()==base.keys()
  def effect(var):
   g=defaultdict(list)
   for i,z in v.items():g[z['lane']].append(float(z[var])-float(base[i][var]))
   delta=sum(sum(a)for a in g.values())/len(v)
   se=math.sqrt(len(g)/(len(g)-1)*sum((sum(a)-delta*len(a))**2 for a in g.values()))/len(v)
   return delta,se
  out.writerow([key,len(v),*[st.mean(float(i[k])for i in v.values())for k in ['hamming','energy','ind','joint','bc','us']],*effect('joint'),*effect('hamming')])
