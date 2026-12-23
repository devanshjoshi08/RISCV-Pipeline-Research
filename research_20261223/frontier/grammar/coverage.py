from simulate import *
from collections import Counter
out=csv.writer(sys.stdout)
out.writerow('model,domain,attempts,ok,masked,unsupported,other,tokens,single,legal_frac,tile_frac,dense_frac'.split(','))
for name in sys.argv[1:]:
 rows=list(csv.DictReader(open(name+'.csv')))
 traces,V,T=read(name)
 for group in list(traces)+['all']:
  status=Counter(r['status']for r in rows if group=='all'or group==r['group'])
  q=traces[group]if group!='all'else sum(traces.values(),[])
  zs=np.asarray([(a,b)for doc in q for _,a,b in doc])
  n=sum(status.values());a=status['ok'];b=status['masked'];c=status['unsupported']
  out.writerow([name,group,n,a,b,c,n-a-b-c,len(zs),np.mean(zs[:,0]==1),np.mean(zs[:,0])/constants[name][0],np.mean(zs[:,1])/V,np.mean(zs[:,1]>=V*.4)])
