import numpy as np,csv,math
from pathlib import Path
s=Path('../routing/calibration.py').read_text();exec(s[s.index('def logistic'):s.index('def evaluate')])
rng=np.random.default_rng(948273)
def evaluate(name,temp,fold):
 r=list(csv.DictReader(open(name+'_chain.csv')))
 def x(k):return np.array([float(d[k])for d in r])
 n=len(r);a=x('acool'if temp<1 else'a')
 d=x('step');q=x('q');h=x('entropy');f=x('matches');gap=x('gap')
 assert np.array_equal(d,np.arange(n)%4)
 use=x('id')%2==fold
 base=np.column_stack([d,d*d,q,q*q,np.log(q),h,h*h,x('len')/192,np.log(gap),np.log1p(f),np.log(x('occurrences')),np.log(x('highest')),
   *[np.array([row['domain']==k for row in r],float)for k in ('cpp','json')],*[f>j for j in (0,1,3,7,14)]])
 def extras(f,u):
  z=np.repeat(f,u.shape[1],axis=0);v=u.ravel()
  return np.column_stack([z,v,np.log(v),np.log(1-v),np.log(v)**2,np.log(1-v)**2,v[:,None]*z,np.log(v)[:,None]*z,np.log(1-v)[:,None]*z])
 def fit(f,y,tr):
  a=f[tr];z=y[tr];mean=a.mean(axis=0);scale=a.std(axis=0)
  def norm(m):return np.column_stack((np.ones(len(m)),(m-mean)/(scale+1e-8)))
  v=norm(a);coef=np.zeros(v.shape[1]);reg=np.eye(len(coef))*16.;reg[0,0]=0
  def pred(m):return 1/(1+np.exp(np.clip(-(m@coef),-100,100)))
  for i in range(14):
   p=pred(v);step=np.linalg.solve((v.T*(p*(1-p)))@v+reg,v.T@(z-p)-reg@coef);coef+=step
   if abs(step).max()<1e-6:break
  return lambda m:pred(norm(m))
 def labels(a,u):
  return (a[:,None]>u).astype(float),np.exp(np.log(1-u)*(1-a[:,None])/np.maximum(a[:,None],1e-70))
 U=np.tile((np.arange(16)+.5)/16,(n,1))
 y,g=labels(a,U);tr=np.repeat(~use,16)
 z=extras(base,U)
 blind=fit(base,a,~use);both=fit(z,y.ravel(),tr);gumbel=fit(z,g.ravel(),tr)
 results=[]
 for domain in ('text','cpp','json'):
  sel=use&np.array([row['domain']==domain for row in r])
  v=a[sel];x0=base[sel];draws=64
  u=rng.random((len(v),draws));y,g=labels(v,u)
  zz=extras(x0,u)
  def box(s):return np.asarray(s).reshape(2,8,16,4,-1).transpose(0,2,4,1,3)
  def cum(x):return np.cumprod(box(x),axis=-1)
  yt,gt=cum(y),cum(g)
  def emit(p,k,truth=yt):
   tentative=p.reshape(*p.shape[:-2],-1)
   order=np.argsort(-tentative,axis=-1,kind='stable')[...,:k]
   val=truth.reshape(*truth.shape[:-2],-1)
   return np.take_along_axis(val,order,axis=-1).sum(axis=-1).mean()
  scores={
   'fixed':np.broadcast_to(-np.arange(4),yt.shape),
   'raw':cum(np.minimum(.95,q[sel]*.8)),
   'blind':cum(blind(x0)),
   'noise':cum(1-u),
   'both':cum(both(zz).reshape(y.shape)),
   'gumbel':cum(gumbel(zz).reshape(y.shape)),
   'clair':cum(v),
   'y':yt,
   'g':gt
  }
  for k in (4,8,16,24):
   results.append([name,temp,fold,domain,k,v[::4].mean(),*[emit(p,k,gt if tag in ('gumbel','g')else yt) for tag,p in scores.items()]])
 return results
with open('chains.csv','w')as h:
 out=csv.writer(h);out.writerow('model,T,fold,domain,k,accept,fixed,raw,blind,noise,both,gumbel,clair,oracle,clairg'.split(','))
 for n in ('smol','qwen'):
  for t in (1,.7):
   for k in range(2):out.writerows(evaluate(n,t,k));h.flush()
