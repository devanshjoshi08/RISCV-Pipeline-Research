"""Floating head probabilities, clipped ticket CDF and exact integer rescaling of the same bins."""
from tickets import *
import os
def check():
    rng=np.random.default_rng(9811)
    rows=[]
    for alpha in [0.,1.,3.,9.,30.]:
        rows.extend((rng.standard_normal((12,MASK))*alpha).astype('f'))
    s=np.stack(rows)
    s[-1,:]=-1e4;s[-1,7]=1
    s[-2,10:]=-np.inf
    @mx.compile
    def fn(x):
        p=mx.softmax(x,axis=-1,precise=True)
        return p,law(x)
    p,y=map(np.array,fn(mx.array(s)))
    assert (np.diff(y)>=0).all()and(y[:,0]>=0).all()and(y[:,-1]==TOTAL).all()
    bins=(p*(1<<30)).astype(np.int64).cumsum(-1)
    gold=(bins*TOTAL+bins[:,[-1]]//2)//bins[:,[-1]]
    assert (np.diff(gold)>=0).all()and(gold[:,0]>=0).all()and(gold[:,-1]==TOTAL).all()
    diff=np.diff(y.astype(np.int64),prepend=0)/TOTAL
    exact=np.diff(gold,prepend=0)/TOTAL
    def tv(a,b):return np.abs(a-b).sum(-1)/2
    for i in range(0,len(y),12):
        t=slice(i,i+12)
        print(i,'endpoint',np.unique(y[t,-1]),'max CDF gap',np.abs(y[t]-gold[t]).max(),
            'max TV against ratio, float, ratio-float',tv(diff[t],exact[t]).max(),tv(diff[t],p[t]).max(),tv(exact[t],p[t]).max())
if __name__=='__main__':check()
