"""Independent adversarial checks with exact rational probabilities, no shared verifier."""
import itertools as it
from fractions import Fraction as F
from collections import Counter
O=F(0)
def condition(Q,K,r,u,L):
    """Lower λ' via all supporting lines of the observed positive-part sum."""
    best=L
    for mask in range(1<<len(K)):
        E=P=O
        for j,(q,e) in enumerate(K):
            if mask>>j&1:E+=e;P+=q
        best=max(best,(E+(Q-P)*L)/Q,((1-u)*E+(Q-P)*r)/(Q-u*P))
    return best
def test(q,e,ns):
    # Proposals 0,1,2 in that order have nonzero probability. Token 3 may be undraftable.
    # Distribution scales deliberately differ and target can contain zeros.
    Q0=sum(q);E=sum(e);p=[x/E for x in e]
    def go(k,p,lam,floors,hidden):
        Q=sum(q[k:]);proposal=[x/Q for x in q[k:]]
        assert sum(p)==sum(proposal)==1
        direct=e[k]/q[k];a=p[0]/proposal[0]
        assert lam>=max(floors)
        # Direct reference consumes a Bernoulli at p[0]/proposal[0].
        # Include the actual tie and points immediately on its two sides.
        probes={O,F(1,3),F(2,3),F(7,8)}
        if 0<a<1:probes.update([a,a-F(1,65536),a+F(1,65536)])
        if not a:probes.add(F(1,65536))
        remaining=list(zip(q[k:3],e[k:3]))
        unsampled=[(q[3],hidden)]
        def g(x,tail):return sum(max(x*d,t)for d,t in remaining+tail)/Q
        full=g(lam,[(q[3],e[3])])
        base=[g(x,unsampled if i==3 else [(q[3],O)])for i,x in enumerate(floors)]
        assert max(base)<=full
        for u in sorted(probes):
            if not 0<=u<1:continue
            ns['events']+=1;ns['k'+str(k)]+=1;ns['ties']+=(u==a)
            real=u<a
            assert real==(direct>lam+u*(full-lam))
            drop=[direct<=l+u*(b-l)for l,b in zip(floors,base)]
            assert drop==sorted(drop),(drop,k)
            assert not(real and any(drop))
            for i,v in enumerate(drop):ns['ruled'+str(i)]+=v
            if real:
                ns['accept']+=1;ns['later']+=k>0;continue
            if k==2:continue
            y=[max(O,x-z)for x,z in zip(p,proposal)]
            assert y[0]==0 and sum(y)>0
            r=[x/sum(y) for x in y[1:]]
            ell=[base[0]];next_hidden=hidden
            if k==0:
                gate=direct/u if u else O
                next_hidden=max(O,Q0*gate-sum(e[:3]))
                assert next_hidden<=e[3]
                ell.extend([max(base[1],gate)]*3)
            else:
                ell.append(max(base[1],direct))
                ell.append(condition(Q,remaining+[(q[3],O)],direct,u,floors[2]))
                ell.append(condition(Q,remaining+unsampled,direct,u,floors[3]))
            assert ell==sorted(ell)and ell[-1]<=full
            go(k+1,r,full,ell,next_hidden)
    go(0,p,O,[O]*4,O)
if __name__=='__main__':
    c=Counter()
    for h in it.product([1,4],repeat=3):
        for tail in [0,1,8]:
            q=list(map(F,(*h,tail)))
            for draws in it.product([0,1,4],repeat=3):
                for t in [1,4]:
                    e=list(map(F,(*draws,t)))
                    test(q,e,c);c['laws']+=1
    print('counter,value')
    for k in sorted(c):print(k,c[k],sep=',')
