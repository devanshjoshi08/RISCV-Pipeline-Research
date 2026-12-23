"""Check conditional and unconditional agreements using rational arithmetic."""
from fractions import Fraction as F
from math import comb
from collections import defaultdict

# Two independent binary heads. Keys are the possible rows.
X = ('00', '01', '10', '11')
q = (F(3,8), F(1,8), F(3,8), F(1,8))
p = (F(1,6), F(1,2), F(1,12), F(1,4))
z = F(1,2)
flow = {(0,1):F(5,24), (2,1):F(1,6), (2,3):F(1,8)}
for i in range(4):
    assert sum(t for (a,b),t in flow.items() if a == i) == max(0, q[i]-p[i])
    assert sum(t for (a,b),t in flow.items() if b == i) == max(0, p[i]-q[i])


def corr(a, b, count):
    """Probability that the actual row ranks among the top count*g costly rows.

    Given y=b, sample count-1 other x's from the reverse mismatch flow.
    Integrate all such draws analytically over the number with a changed A.
    """
    g = max(0, z*p[b]-q[b])/(p[b]-q[b])
    if count == 'best':
        return F(3,4) if (a,b)==(2,1) else F(0)
    rate = sum(t for (i,j),t in flow.items() if b==j and X[i][0]!=X[j][0]) / (p[b]-q[b])
    changed = int(X[a][0] != X[b][0])
    value = F(0)
    for k in range(count):
        mass = comb(count-1,k) * rate**k * (1-rate)**(count-1-k)
        prob = min(1, g*count/(k+1)) if changed else max(0,(g*count-k)/(count-k))
        value += mass * prob
    return value


def table(n):
    stop = defaultdict(F)
    cont = defaultdict(F)
    for i in range(4):
        stop[i,i] = min(q[i],p[i]) - min(q[i],z*p[i])
    for (i,j), t in flow.items():
        h = corr(i, j, n)
        stop[i,j] += t*(1-h)
        cont[i,j] += t*h
    for j in range(4):
        assert sum(stop[i,j] for i in range(4)) == (1-z)*p[j]
        assert sum(cont[i,j] for i in range(4)) == max(0,z*p[j]-q[j])
    whole = sum(stop[i,i] for i in range(4))/(1-z)
    projected = [sum(t for (i,j),t in stop.items() if X[i][d] == X[j][d])/(1-z) for d in (0,1)]
    assert whole == F(1,4)
    print(n, whole, *projected, float(projected[0]))
    return projected[0]


if __name__ == '__main__':
    print('rank_count whole_STOP A_STOP B_STOP A_STOP_decimal')
    values = [table(n) for n in (1,2,3,4,8,16,64,256,'best')]
    assert values[0] == F(7,9) and values[-1] == F(11,12)
    assert all(a <= b for a,b in zip(values,values[1:]))
