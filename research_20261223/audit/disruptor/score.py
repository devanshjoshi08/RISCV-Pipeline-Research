from pathlib import Path
import csv,sys,statistics as st,collections
med=st.median
def records(pattern):
    z=collections.defaultdict(dict); checks=collections.defaultdict(set)
    for path in sorted(Path('.').glob(pattern)):
        for raw in csv.DictReader(path.open()):
            seed,rep,s,p,c,d,a,n,t,b,e,chk=map(int,raw.values())
            if rep<0:continue
            assert n==262144
            checks[d].add(chk)
            z[(s,p,c,d)][(seed,rep,a)]=(t/n,c*n/b,e/(n*c))
    for k,v in checks.items():assert len(v)==1
    return z
cl=records('classes*.csv')
org=records('stock*.csv')
o=csv.writer(sys.stdout,lineterminator='\n')
o.writerow(['size','p','c','d','n','stock','packed','perm','pad','rperm','rpad','permlow','permhigh','batch0','batchP','empty0','emptyP','winsP','seedsP'])
for k,v in sorted(cl.items()):
    key=[(s,r)for s,r,a in v if a==1]
    def metric(a,i):
        return med(v[s,r,a][i]for s,r in key)
    def ratio(a):
        return [v[s,r,1][0]/v[s,r,a][0]for s,r in key]
    q=st.quantiles(ratio(17),n=4)
    srat='/'.join(f'{med([v[s,r,1][0]/v[s,r,17][0] for s,r in key if s==seed]):.3f}'for seed in sorted({s for s,r in key}))
    o.writerow([*k,len(key),round(med(a[0]for a in org[k].values()),3) if k in org else '-',*[round(a,3)for a in (metric(1,0),metric(17,0),metric(16,0),med(ratio(17)),med(ratio(16)),q[0],q[2],metric(1,1),metric(17,1),metric(1,2),metric(17,2))],sum(x>1 for x in ratio(17)),srat])
