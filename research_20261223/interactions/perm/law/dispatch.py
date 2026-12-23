"""Strong R and service-round controls. Cost in rows plus alpha per extra round."""
from block import *
import json
rows=list(csv.DictReader(open('schedule.csv')))
rng=np.random.default_rng(523319)
def arm(t,n):
    return np.stack([t[:n].mean(),t[n:].mean()])
def one(m,K):
    w=confidence(m,K);n=len(w)//2
    x=rng.exponential(size=(len(w),512,m))
    level=np.partition(x/w[:,None,:],K-1,axis=2)[:,:,K-1]
    probes=(x<=level[:,:,None]).sum(-1)
    assert np.all((probes>=K)&(probes<=m))
    for alpha in (0,4,16,64):
        d=[('dense',m,np.array([m,m]))]
        for r in range(K,m):
            a=arm(probes>r,n)
            d.append(('E',r,r+a*(m-r+alpha)))
            batches=(probes+r-1)//r
            cost=arm(np.minimum(m,batches*r)+alpha*(batches-1),n)
            d.append(('repeatE',r,cost))
            if K==1 and r in (4,8,16):
                lp=[float(t['policy']) for t in rows if int(t['m'])==m and int(t['r'])==r]
                assert len(lp)==6
                b=1-arm(np.array(lp),3)
                d.append(('lp',r,r+b*(m-r+alpha)))
        for name,allowed in [('dense',('dense',)),('E',('dense','E')),('E_lp',('dense','E','lp')),('repeat',('dense','E','repeatE')),('all',('dense','E','repeatE','lp'))]:
            alg,r,cost=min((f for f in d if f[0] in allowed),key=lambda f:f[2][0])
            yield [m,K,alpha,name,alg,r,*cost]
def main():
    with open('cost.csv','w') as f:
        out=csv.writer(f);out.writerow(['m','K','alpha','available','selected','r','fit','test'])
        for K in (1,2,4):
            for m in range(32,0,-K):out.writerows(one(m,K))
    rows=list(csv.DictReader(open('cost.csv')))
    print('K alpha dense E E_lp repeated all used_lp')
    for K in (1,2,4):
        for a in (0,4,16,64):
            p=[t for t in rows if int(t['K'])==K and int(t['alpha'])==a]
            sums=[sum(float(t['test']) for t in p if t['available']==s)for s in ('dense','E','E_lp','repeat','all')]
            print(K,a,*['%.3f'%v for v in sums],sum(t['selected']=='lp' and t['available']=='all' for t in p))
if __name__=='__main__':main()
