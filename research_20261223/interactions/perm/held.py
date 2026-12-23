"""Fixed text, random nested masks. Estimate TLC success and fallback overlap."""
from mdlm import MDLM,torch,np,bos,mask,home
from tokenizers import Tokenizer
from math import comb
import csv,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def pair(a,b,n,rng):
    p=a/a.sum();q=b/b.sum()
    def draw(d,n):
        c=d.cumsum()
        return np.searchsorted(c,rng.random(n)*c[-1],side='right')
    u=draw(p,n)
    bad=rng.random(n)>q[u]/p[u]
    v=u.copy()
    if bad.any():v[bad]=draw(np.maximum(q-p,0),bad.sum())
    return u,v
class Candidates:
    """Counts under uniform proposals with replacement. Labels are original row indices."""
    def __init__(self,n,b,m,rng):
        self.N=n;self.B=b;self.m=m;self.rng=rng
        self.I=rng.integers(m,size=(n,b))
        self.ii=np.arange(n)[:,None]
        self.C=np.zeros((n,m),dtype='i4')
        np.add.at(self.C,(self.ii,self.I),1)
        self.count=self.C[self.ii,self.I]
        self.first=np.ones_like(self.I,dtype=bool)
        for j in range(1,b):self.first[:,j]=(self.I[:,j,None]!=self.I[:,:j]).all(axis=1)
        self.distinct=self.first.sum(axis=1)
        xx,ww=np.polynomial.legendre.leggauss((b+1)//2)
        self.t=(xx+1)/2;self.w=ww/2
    def evaluate(self,P,Q):
        n,m=self.N,self.m
        x=np.empty((n,m),dtype='i4');y=x.copy();u=x.copy();v=x.copy()
        for i in range(m):
            p,q=P.s[i],Q.s[i]
            x[:,i],y[:,i]=pair(p,q,n,self.rng)
            u[:,i]=x[:,i];v[:,i]=y[:,i]
            for j in np.unique(self.C[:,i]):
                if j==0:continue
                loc=np.nonzero(self.C[:,i]==j)[0]
                a=p*(1-P.c[i])**j
                b=q*(1-Q.c[i])**j
                u[loc,i],v[loc,i]=pair(a,b,len(loc),self.rng)
        def norm(a):return a/a.sum(axis=1)[:,None]
        w=P.c[np.arange(m),x];z=Q.c[np.arange(m),y]
        dense=(np.minimum(norm(w),norm(z))*(x==y)).sum(axis=1)
        common=(1/(1+w.sum(axis=1)[:,None]-w)).sum(axis=1)
        races=np.zeros(n)
        for ix in range(0,n,128):
            h=slice(ix,ix+128)
            d=1/np.maximum(w[h,:,None]/w[h,None,:],z[h,:,None]/z[h,None,:]).sum(axis=1)
            races[h]=(d*(x[h]==y[h])).sum(axis=1)
        def propose(A,B,Y):
            h,g=A.mass(Y),B.mass(Y)
            p=A.c[self.I,Y[self.ii,self.I]]
            firstprob=np.c_[np.ones(n),np.cumprod(1-p[:,:-1],axis=1)]*p
            return (firstprob*np.minimum(1,g/h)).sum(axis=1)/A.alpha
        good=np.minimum(P.alpha,Q.alpha)
        both=.5*good*(propose(P,Q,x)+propose(Q,P,y))
        a=norm(P.c[np.arange(m),u]);b=norm(Q.c[np.arange(m),v])
        neither=(1-np.maximum(P.alpha,Q.alpha))*(np.minimum(a,b)*(u==v)).sum(axis=1)
        pq=np.maximum(P.alpha-Q.alpha,0)*(np.minimum(P.mass(v),b[self.ii,self.I])*self.first).sum(axis=1)
        qp=np.maximum(Q.alpha-P.alpha,0)*(np.minimum(Q.mass(u),a[self.ii,self.I])*self.first).sum(axis=1)
        score=both+neither+pq+qp
        if len(sys.argv)==3:
            return [w.mean(),common.mean(),dense.mean(),races.mean(),score.mean(),(score-races).std()/n**.5,good.mean(),self.distinct.mean(),*( (m-(m-self.distinct)*law.alpha).mean() for law in [P,Q])]
        if len(sys.argv)>3 and sys.argv[3]=='order':
            P.ordered=True;Q.ordered=True
            both=.5*good*(propose(P,Q,x)+propose(Q,P,y))
            pq=np.maximum(P.alpha-Q.alpha,0)*(np.minimum(P.mass(v),b[self.ii,self.I])*self.first).sum(axis=1)
            qp=np.maximum(Q.alpha-P.alpha,0)*(np.minimum(Q.mass(u),a[self.ii,self.I])*self.first).sum(axis=1)
            reveal=both+neither+pq+qp
            return [reveal.mean(),(score-reveal).std()/n**.5,w.mean(),common.mean(),dense.mean(),races.mean(),score.mean(),(score-races).std()/n**.5,good.mean(),self.distinct.mean(),*( (m-(m-self.distinct)*law.alpha).mean() for law in [P,Q])]
        # Same multiset and exact gate, now revealing all latent token values first.
        def revealed(light):
            val=light[self.ii,self.I];j=self.count
            hit=1.-np.prod(1.-val,axis=1)
            pieces=(1.-val[:,:,None]*(1.-self.t))**j[:,:,None]
            prod=np.where(self.first[:,:,None],pieces,1.).prod(axis=1)
            prob=j*val*(prod[:,None,:]/(1.-val[:,:,None]*(1.-self.t))*self.w).sum(axis=2)
            assert np.max(abs((prob*self.first).sum(axis=1)-hit))<1.e-8
            return hit,prob/hit[:,None]
        h1,u1=revealed(w);h2,u2=revealed(z)
        same=self.first*(x[self.ii,self.I]==y[self.ii,self.I])
        reveal=np.minimum(h1,h2)*(same*np.minimum(u1,u2)).sum(axis=1)+(1.-np.maximum(h1,h2))*dense
        reveal+=np.maximum(0,h1-h2)*(same*np.minimum(u1,norm(z)[self.ii,self.I])).sum(axis=1)
        reveal+=np.maximum(0,h2-h1)*(same*np.minimum(u2,norm(w)[self.ii,self.I])).sum(axis=1)
        return [reveal.mean(),(score-reveal).std()/n**.5,w.mean(),common.mean(),dense.mean(),races.mean(),score.mean(),(score-races).std()/n**.5,good.mean(),self.distinct.mean(),*( (m-(m-self.distinct)*law.alpha).mean() for law in [P,Q])]
class Law:
    def __init__(self,can,c,s):
        self.can=can;self.c=c;self.s=s
        m=can.m;n=can.B
        J=can.count;I=can.I
        M=np.ones((m,J.max()+1))
        for i in range(m):
            x=s[i].copy()
            for j in range(1,can.C[:,i].max()+1):
                x*=1-c[i];M[i,j]=x.sum()
        self.M=M;self.ordered=False
        self.alpha=1-np.where(can.first,M[I,J],1.).prod(axis=1)
        assert self.alpha.min()>0
        t=can.t
        poly=np.ones((*I.shape,len(t)))
        for j in range(1,J.max()+1):
            k=J==j
            poly[k]=sum(comb(j,l)*M[I[k],l,None]*t**(j-l)*(1-t)**l for l in range(j+1))
        self.factor=np.where(can.first[:,:,None],poly,1.).prod(axis=1)[:,None,:]/poly
    def mass(self,Y):
        can=self.can;I=can.I;J=can.count
        X=Y[can.ii,I]
        p=self.c[I,X];s=self.s[I,X]
        if self.ordered:
            counts=np.zeros_like(can.C);prefix=np.ones(can.N)
            result=np.zeros_like(counts,dtype='f8')
            for k in range(can.B):
                i=I[:,k];row=np.arange(can.N);d=counts[row,i]
                f=prefix/self.M[i,d]
                result[row,i]+=p[:,k]*s[:,k]*(1-p[:,k])**d*f
                prefix=f*self.M[i,d+1];counts[row,i]+=1
            assert np.max(abs(prefix+self.alpha-1))<1e-10
            return result[can.ii,I]/self.alpha[:,None]
        f=(1-p[:,:,None]*(1-can.t))**(J[:,:,None]-1)
        return J*s*p*(f*self.factor*can.w).sum(axis=2)/self.alpha[:,None]
def run(N,texts):
    tok=Tokenizer.from_file(str(home/'tokenizer.json'));mdl=MDLM()
    out=csv.writer(sys.stdout,lineterminator='\n')
    if len(sys.argv)==3:out.writerow('doc,tokens,masked,age,B,samples,confidence,race_rows,dense,race,sparse,delta_se,both,set_size,p_rows,q_rows'.split(','))
    else:out.writerow(('doc,tokens,masked,age,B,samples,'+('ordered' if sys.argv[3]=='order' else 'fixed_latent')+',paired_se,confidence,race_rows,dense,race,sparse,delta_se,both,set_size,p_rows,q_rows').split(','))
    for doc in texts:
        txt=(D/'prose.txt').read_text().splitlines()[doc]
        ids=torch.tensor([bos]+tok.encode(txt,add_special_tokens=False).ids[:127])
        assert len(ids)==128
        rng=np.random.default_rng(62361+doc)
        order=rng.permutation(np.arange(1,len(ids)))
        states={}
        for m in (24,64,96):
            rows=order[:m]
            def probabilities(age):
                x=ids.clone()
                x[order[:m+age]]=mask
                logits=mdl.head(mdl.hidden(x[None])[0,rows]).numpy()[:,:mask].astype('f8')
                def norm(t):
                    v=np.exp(t-t.max(axis=1)[:,None]);return v/v.sum(axis=1)[:,None]
                return norm(logits),norm(logits/.8)
            target=probabilities(0)
            for age in (1,4):
                proposal=probabilities(age)
                for B in [4,8,16]:
                    can=Candidates(N,B,m,rng)
                    P=Law(can,*target);Q=Law(can,*proposal)
                    r=can.evaluate(P,Q)
                    out.writerow([doc,len(ids),m,age,B,N,*['%.9g'%v for v in r]])
                sys.stdout.flush()
if __name__=='__main__':run(int(sys.argv[1]),map(int,sys.argv[2]))
