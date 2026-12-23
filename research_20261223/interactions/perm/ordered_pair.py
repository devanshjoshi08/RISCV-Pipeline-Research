"""Rational test of posterior propagation for two reveals from frozen logits."""
from atoms import F,counts,Counter,norm,select,latent,marginal,Random,tv
def exact(s,w):
    obs=Counter()
    for y,a in latent(s):
        r=[b[v] for b,v in zip(w,y)];z=sum(r)
        for i,m in enumerate(r):
            for j,n in enumerate(r):
                if i!=j:obs[i,y[i],j,y[j]]+=a*m/z*n/(z-m)
    assert sum(obs.values())==1
    return obs
def check(s,w,B):
    assert B<=4
    p=exact(s,w);q=Counter();bad=Counter()
    for n,mass in counts(len(s),B):
        _,f,post=marginal(s,w,n)
        if f:
            for key,b in exact(post,w).items():
                q[key]+=b*f*mass;bad[key]+=b*f*mass
        for t,weight in ((F(0),F(1,6)),(F(1,2),F(2,3)),(F(1),F(1,6))):
            for i,k in enumerate(n):
                if not k:continue
                others=[j for j in range(len(n)) if j!=i]
                tilt=[];z=mass*weight
                for j in others:
                    a=[h*(1-(1-t)*g)**n[j] for h,g in zip(s[j],w[j])]
                    z*=sum(a);tilt.append(norm(a))
                wx=[w[j] for j in others]
                ok=select(tilt,wx);no=select([s[j] for j in others],wx)
                for v,(a,b) in enumerate(zip(s[i],w[i])):
                    r=z*k*a*b*(1-(1-t)*b)**(k-1)
                    for j,u in ok:
                        q[i,v,others[j],u]+=r*ok[j,u]
                        bad[i,v,others[j],u]+=r*no[j,u]
    assert tv(p,q)==0 and sum(bad.values())==1
    return tv(p,bad)
def main():
    rng=Random(11512)
    def row():return norm([F(rng.randint(1,8)),F(rng.randint(1,8))])
    for B in [1,2,3,4]:
        vals=[check([row()for k in range(3)],[row()for k in range(3)],B) for i in range(12)]
        print(B,len(vals),'ok','forgetful',sum(v>0 for v in vals),'worst TV',float(max(vals)),flush=True)
if __name__=='__main__':main()
