"""Closed forms at homogeneous weights for arbitrary K."""
from exact import *
from math import exp,log1p,log
def exp_mass(m,r,d,a):
    if r==m or a==1:return F(1)
    # Tau=E_(r+1) and E_(d)/a < Tau iff a*gap > (1-a)*E_(d).
    # Survival conditioned on gap follows from binomial tail for the dth order statistic.
    def moment(b):
        return prod(F(m-i)*(1-a)/((m-i)*(1-a)+a*b) for i in range(d,r+1))
    fail=sum(comb(m,i)*sum((-1)**j*comb(i,j)*moment(m-i+j) for j in range(i+1))for i in range(d))
    return 1-fail
def report():
    print('m R K a minimizing_k optimal exp ratio')
    for m,r in ((32,8),(128,16),(256,32),(1024,16)):
        for d in (1,2,4):
            for v in (2,8,16,32,64,256,1024):
                a=F(1,v);b,k=bound(m,r,d,a);e=exp_mass(m,r,d,a)
                assert 0<e<=b<=1
                print(m,r,d,a,k,*['%.9g'%float(x) for x in (b,e,b/e)])
if __name__=='__main__':report()
