# Post-discovery descriptive autocorrelation. No significance interpretation.
from statistics import median
import math,csv,sys
for path in sys.argv[1:]or ('m5phase_summary.csv','m5phase_alu_summary.csv'):
 z=list(csv.DictReader(open(path)))
 print(path)
 for k in ('natural','pre','mid','post','alu_pre','alu_post','pre257','pre272','post257','post272','pc257','pc266'):
    q=[r for r in z if r['kind']==k]
    if k!='natural':
       print(k,round(median(float(r['med_ns'])for r in q)),round(median(float(r['med_ns'])for r in q[14:])),sum(float(r['med_ns'])<150 for r in q),sorted({int(r['ip_dist'])for r in q})[:4],len(set(r['ldap_pc128']for r in q)))
       continue
    for r in q:
       assert int(r['ip_dist'])-int(r['q'])==int(q[0]['ip_dist'])
    print('dist offset',int(q[0]['ip_dist'])-160,'loop offset',int(q[0]['loop'])-160)
    a={int(r['q'])+160:float(r['med_ns'])for r in q}
    residues={n:median(a[j]for j in range(n-4,n+5))-a[n]for n in range(192,412)}
    def corr(vals):
       x,y=zip(*vals);mx=sum(x)/len(x);my=sum(y)/len(y)
       return sum((u-mx)*(v-my)for u,v in vals)/math.sqrt(sum((v-mx)**2 for v in x)*sum((v-my)**2 for v in y))
    def lag(k):
       return round(corr([(residues[j],residues[j+k])for j in range(192,412-k)]),3)
    print('top correlations',sorted([(lag(p),p)for p in range(2,65)],reverse=True)[:8],'32',lag(32))
    print('192–279',[(k,round(a[k]),int(q[k-160]['ip_dist']),int(q[k-160]['loop']),int(q[k-160]['ldap_pc128']))for k in range(192,280)if q[k-160]['cheaper20'] and int(q[k-160]['cheaper20'])>=9])

