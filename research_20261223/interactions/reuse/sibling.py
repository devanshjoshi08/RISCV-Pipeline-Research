"""Immediate-sibling proposal marginalization, exact arithmetic."""
from verify import F,ONE,ZERO,normalize,acceptance,Enumeration,example
def posterior(q,p,z,y,cut):
    """Law of preceding old draft token given its correction or retained value."""
    if cut:alpha=ZERO
    else:
        assert z<1 and p[y]>0
        alpha=(max(ZERO,q[y]-z*p[y])-max(ZERO,q[y]-p[y]))/((1-z)*p[y])
    assert 0<=alpha<=1
    atom=tuple(F(i==y) for i in range(len(q)))
    if alpha==1:return atom
    d=normalize(tuple(max(ZERO,b-a) for a,b in zip(p,q)))
    return tuple(alpha*a+(1-alpha)*b for a,b in zip(atom,d))
def mix(weights,rows):
    return tuple(sum(v*r for v,r in zip(weights,col)) for col in zip(*rows))
class Siblings:
    def __init__(self,mode='all',cap=None):
        self.mode=mode;self.cap=cap
        self.active=ZERO;self.extra=ZERO;self.uses=ZERO
    def __call__(self,P,base,x,q,p,k,emit,tail,w):
        z=acceptance(x,q,p)
        out=[]
        for i,v in enumerate(tail,k+1):
            j=i-1;u=x[j];y=emit[-1] if j==k else tail[j-k-1];cut=j==k
            self.uses+=w
            enabled=(self.mode=='all' or self.mode=='first' and cut or self.mode=='later' and not cut or self.mode=='last' and i==len(x)-1)
            if not enabled:
                out.append(p[i]);continue
            weights=posterior(q[j],p[j],z[j],y,cut)
            assert weights[u]>0
            cell=sorted(range(len(weights)),key=lambda a:-q[j][a])[:self.cap]
            if u not in cell:cell=[u]
            members=[a for a in cell if weights[a]]
            assert u in members
            if len(members)>1:
                self.active+=w;self.extra+=w*(len(members)-1)
            rows=[P[base+x[:j]+(a,)] for a in members]
            out.append(mix(normalize([weights[a] for a in members]),rows))
        return tuple(out)
def run(P,Q,L,K,bonus=False):
    for mode,cap in [('all',1),('first',None),('later',None),('last',None),('all',2),('all',None)]:
        lab=Siblings(mode,cap)
        e=Enumeration(P,Q,L,K,bonus,labeler=lab).run()
        yield mode,cap,e,lab
if __name__=='__main__':
    from sweep import shift
    for name,data,L in [('base',example(),3),('binary_shift',shift(2,6),6),('ternary_shift',shift(3,4),4)]:
        print(name)
        for mode,cap,e,lab in run(*data,L,L):
            print(mode,cap,'calls',e.calls,'accepts',e.accepts,'TV',e.tv,'gap',e.gap,'extra_rows',lab.extra,'activated',lab.active)
