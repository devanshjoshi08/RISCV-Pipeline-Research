"""Three-step binary counterexample with all outcome probabilities positive."""
from chain import *

m=Fixture(0,3,2,3,True)
m.q=binary((2,2),3)
p=binary((1,1),3)
laws=(binary((1,2),3),m.q,p)
m.p={prefix:laws[len(prefix)] for prefix in m.p}
m.oracle=Counter({x:prod(size(a)[i]for i,a in zip(x,laws))
                  for x in product(m.alphabet,repeat=3)})
assert sum(m.oracle.values())==9**3
salt=(18,28)
joint=perm(m.q,p,salt)
leaf=perm(m.q,p,salt,False)
cost=ticks(m.q,p,salt)
for u in pool(m.q):
    print('last',u,'->',joint[u],leaf[u],cost[u])
assert Counter(leaf[u][0]for u,v in cost.items()if v>5)==Counter({(0,1):1,(1,0):1})
for mode in ['joint','time_used','time_redraw','time_all']:
    r=simulate(m,mode,3)
    print(mode,*r)
    assert r[0]==(Fraction(10,243) if mode=='time_all' else 0)
