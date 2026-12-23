"""Coverage on the first 32-position block, fit only by m,R on first three contexts."""
from smooth import *
import csv
data=np.load('block.npz')
def confidence(m,K):
    return np.vstack([data[f'l{i}k{K}m{m}'] for i in range(6)])
def exp_success(w,r,K):
    n,m=w.shape
    if r>=m:return np.ones(n)
    if r<K:return np.zeros(n)
    rng=np.random.default_rng(46621+m*123+r+K)
    x=rng.exponential(size=(n,128,m))
    return (np.partition(x/w[:,None,:],K-1,axis=2)[:,:,K-1]<np.partition(x,r,axis=2)[:,:,r]).mean(axis=1)
def one(out):
    for m in range(32,4,-1):
        w=confidence(m,1);n=len(w)//2
        for r in (4,8,16):
            if r>=m:continue
            D=128;best=-1
            e=exp_success(w,r,1)
            for a in (0.0001,1/256,1/128,1/64,1/32,.04,1/16,1/8,1/4,.4,.6):
                y=objective(w,r,a);x,ints,den=fit(m,r,a,D,y[:n].mean(axis=0))
                s=y@x
                if s[:n].mean()>best:
                    best=s[:n].mean();choice=a,s,ints,den
            a,s,ints,den=choice
            certify(m,r,a,D,ints,den)
            assert s.max()<=1.
            for lane in range(6):
                j=slice(lane*32,lane*32+32)
                out.writerow([m,r,lane,a,w[j].mean(),e[j].mean(),s[j].mean(),best>e[:n].mean()])
def lengths():
    with open('schedule.csv','w') as f:
        out=csv.writer(f);out.writerow(['m','r','case','a','mean','exp','policy','switch'])
        one(out)
def summarize():
    rows=list(csv.DictReader(open('schedule.csv')))
    print('R m_block avg_weight E_success LP_success switch_success E_rows LP_rows switch_rows')
    for r in (4,8,16):
        for lo,hi in ((25,32),(17,24),(9,16),(5,8),(1,32)):
            d=[x for x in rows if int(x['case'])>=3 and lo<=int(x['m'])<=hi and int(x['r'])==r]
            if not d:continue
            v=np.array([[float(x['mean']),float(x['exp']),float(x['policy']),float(x['policy'] if x['switch']=='True' else x['exp'])] for x in d])
            m=np.array([int(x['m']) for x in d])
            costs=(r+(m[:,None]-r)*(1-v[:,1:])).sum(0)/3
            costs+=sum(range(lo,min(r,hi)+1))
            print(r,lo,*['%.5f'%x for x in [*v.mean(0),*costs]],flush=True)
if __name__=='__main__':lengths();summarize()
