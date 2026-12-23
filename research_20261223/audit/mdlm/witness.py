from panel import paths
from tickets import *
import os
@mx.compile
def route(q,p,u):
    x=locate(q,u)
    y=couple(q,p,u,x)
    return x,y
def one(path):
    z=np.load(path)
    q,p=z['q'],z['p']
    def hist(c):return np.diff(np.r_[0,c.astype('int64')])
    shortq=np.minimum(q,TOTAL);shortp=np.minimum(p,TOTAL)
    a=hist(q);b=hist(p)
    aa=hist(shortq);bb=hist(shortp)
    shared=np.minimum(aa,b);lost=aa-shared
    dst=np.maximum(b-a,0)
    extra=hist(np.minimum(dst.cumsum(),lost.sum()))
    alt=shared+extra
    # Exhibit legal raw draws which reach an output exceeding its direct count.
    if alt.sum()<TOTAL:
        k=len(a);r=dst.sum()
    else:
        k=int(np.where(alt>bb)[0][0])
        if shared[k]>bb[k]:
            u=int(q[k]-a[k]+bb[k]);r=None
        else:r=dst[:k].sum()+bb[k]-shared[k]
    if r is not None:
        i=int(np.searchsorted(lost.cumsum(),r,side='right'))
        u=int(q[i]-a[i]+shared[i]+r-lost[:i].sum())
    assert 0<=u<TOTAL
    def replay(x,y):return tuple(int(v.item())for v in route(mx.array(x),mx.array(y),mx.array(u,dtype=mx.int32)))
    old=replay(q,p);new=replay(shortq,shortp)
    assert old[1]==k
    print(path.name,u,old,new,'extra',int(alt[k]-bb[k]) if k<len(a)else int(TOTAL-alt.sum()))
if __name__=='__main__':
    for path in sorted(Path(__file__).parent.glob('law-*.npz')):one(path)
