from pathlib import Path
from tempfile import TemporaryDirectory
import collections, math, subprocess
import numpy as np
# Build a temporary copy of the frozen sampler. Emit numerical model states and RNG draws in memory.
def binary(root):
    src=Path('infer.cc').read_text().split('int main(')[0]
    def patch(old,new):
        nonlocal src
        assert src.count(old)==1,old
        src=src.replace(old,new)
    patch('return ldexp(double(r()>>12)+0.5,-52);','double u=ldexp(double(r()>>12)+0.5,-52);cout<<"U "<<u<<"\\n";return u;')
    patch('v=normal(r);return x;',r'''v=normal(r);cout<<"N";for(double z:x)cout<<" "<<z;cout<<"\n";return x;''')
    patch('auto v=tick();',r'''
   for(int i=0;i<=m;i++){
     Eps seq;net.forward(x+i,times+i,1,&seq);assert(seq==pred[i]);
     cout<<"P "<<times[i];for(double a:x[i])cout<<" "<<a;for(double a:pred[i])cout<<" "<<a;cout<<"\n";
   }
   auto v=tick();''')
    patch('z.verify+=tick()-v;',r'''cout<<"Y "<<chosen;for(double a:out)cout<<" "<<a;cout<<"\n"; z.verify+=tick()-v;''')
    src+=r"""
int main(){
 init();Net net;cout<<setprecision(17);
 for(int id:{3,15})for(auto mode:{Seq,Token,Collapse,Lazy,CDF,Stop}){
  const int m=mode==Seq?0:8;
  cout<<"J "<<id<<" "<<mode<<" "<<m<<"\n";
  run(net,Job{id,1031+771*id,m,0,mode});
 }
}
"""
    exe=Path(root)/'instrumented'
    subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-framework','Accelerate','-x','c++','-','-o',str(exe)],input=src,text=True,check=True)
    return exe
def stream(fp,k):
    r=next(fp).split();assert r[0]==k,(k,r[0])
    return np.array([float(v) for v in r[1:]])
def replay(fp):
    absmax=collections.defaultdict(float)
    counts=collections.Counter()
    def verify(k,a,b):
        err=np.max(np.abs(a-b));assert err<1.e-8,(k,err)
        absmax[k]=max(err,absmax[k]);counts[k]+=1
    # Direct scheduler. Reverse labels t go from 99 downwards.
    a=np.cos((np.arange(101)/100+0.008)*np.pi/2.016)**2
    alphas=np.maximum(0.001,a[1:]/a[:-1]);ac=alphas.cumprod()
    prev=np.r_[1.,ac[:-1]];beta=1-alphas
    std=np.sqrt((1-prev)*beta/(1-ac))
    def mu(t,x,x0):return (beta[t]*np.sqrt(prev[t])*x0+np.sqrt(alphas[t])*(1-prev[t])*x)/(1-ac[t])
    def u():return float(stream(fp,'U')[0])
    def noise():return stream(fp,'N')
    for case in range(12):
        id,mode,k=map(int,stream(fp,'J'));x=noise();anchor=np.zeros(20);t=99
        while t>=0:
            m=min(t,k)
            eps=[noise() for _ in range(m)]
            records=np.array([stream(fp,'P') for _ in range(m+1)])
            ts=records[:,0].astype(int)
            xs=records[:,1:21];pred=records[:,21:]
            assert list(ts)==list(range(t,t-m-1,-1))
            verify('prefix',xs[0],x)
            b=ac[ts,None]
            clean=np.clip((xs-pred*np.sqrt(1-b))/np.sqrt(b),-1.,1.)
            P=[mu(j,a,c) for j,a,c in zip(ts,xs,clean)]
            Q=[mu(j,a,anchor) for j,a in zip(ts,xs)]
            Z=[1.];R=[]
            for i in range(m):
                s=std[t-i]
                verify('proposal',Q[i]+s*eps[i],xs[i+1])
                qnorm=np.linalg.norm(xs[i+1]-Q[i])/s
                pnorm=np.linalg.norm(xs[i+1]-P[i])/s
                R.append(math.exp(.5*(qnorm*qnorm-pnorm*pnorm)))
                Z.append(min(1.,R[-1]*Z[-1]))
            chosen=m
            if mode==1:
                for i in range(m):
                    if u()>=R[i]:chosen=i;break
            elif m and u()>=Z[-1]:
                chosen=-1
                for i in reversed(range(m)):
                    z,r=Z[i],R[i];s=std[t-i]
                    assert z*r<1
                    if z==1:pass
                    elif mode==4:
                        dir=(P[i]-Q[i])/s;d=np.linalg.norm(dir);direction=dir/d
                        cut=d/2-math.log(z)/d
                        def tail(x):return math.erfc(x/math.sqrt(2))/2
                        def surplus(x):return z*tail(x-d)-tail(x)
                        extra=surplus(cut)
                        if u()>=extra/(extra+1.-z):continue
                        quantile=u();normal=noise()
                    elif mode==5:
                        while u()<z:
                            y=P[i]+s*noise()
                            score=math.log(z)+.5*(np.linalg.norm(y-Q[i])**2-np.linalg.norm(y-P[i])**2)/s**2
                            if score>0 and u()<1-math.exp(-score):break
                        else:continue
                    elif r>=z or u()>=(z-r)/(1-z*r):continue
                    chosen=i;break
                assert chosen>=0
            if chosen==m:
                y=P[m].copy()
                if t!=m:y+=std[t-m]*noise()
                kind='bonus'
            elif mode in [1,2,3] or Z[chosen]==1:
                direction=P[chosen]-Q[chosen];direction=direction/np.linalg.norm(direction)
                mid=(P[chosen]+Q[chosen])*.5
                y=xs[chosen+1]-2*direction*direction.dot(xs[chosen+1]-mid)
                kind='reflected'
            elif mode==4:kind='cdf'
            else:kind='stop'
            out=stream(fp,'Y');assert out[0]==chosen
            if kind=='cdf':
                projected=(out[1:]-Q[chosen])/s
                q=projected.dot(direction)
                verify('quantile',surplus(q)/extra,quantile)
                verify('orthogonal',projected-q*direction,normal-normal.dot(direction)*direction)
            else:verify(kind,out[1:],y)
            x=out[1:];t-=chosen+1;anchor=clean[chosen]
            counts['rows']+=m+1;counts['steps']+=chosen+1
    assert not fp.readline() and counts['steps']==1200
    print('checks',dict(counts))
    print('max_abs',{k:float(v) for k,v in absmax.items()})
with TemporaryDirectory(dir='.') as tmp:
    proc=subprocess.Popen([str(binary(tmp))],stdout=subprocess.PIPE,text=True)
    try:replay(proc.stdout)
    finally:proc.stdout.close()
    assert proc.wait()==0
