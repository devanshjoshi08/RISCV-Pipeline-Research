import numpy as np,csv,math
from pathlib import Path
s=Path('../routing/calibration.py').read_text();exec(s[s.index('def logistic'):s.index('def evaluate')])
rng=np.random.default_rng(6240953)
def experiment(name,source,cooling):
 r=[d for d in csv.DictReader(open(name+'.csv'))if d['source']==source]
 def x(k):return np.array([float(d[k])for d in r])
 n=len(r);a=x('acool'if cooling else'a')
 draws=128
 U=rng.random((n,draws))
 Q=np.tile((np.arange(32)+.5)/32,(n,1))
 u=np.concatenate((Q,U),axis=1)
 q=x('q');h=x('entropy')
 base=[q,q*q,np.log(q),np.log(1.000001-q),h,h*h,q*h,x('len')/192]
 for d in ('cpp','json'):base.append(np.array([row['domain']==d for row in r],float))
 if source=='lookup':
  base.extend([np.log1p(x(k))for k in ('occurrences','highest','gap','matches')])
  base.extend([x('matches')>i for i in (0,1,3,7,14)])
 f=np.column_stack(base)
 z=np.repeat(f,u.shape[1],axis=0)
 v=u.ravel()
 extra=np.column_stack([v,np.log(v),np.log(1-v),np.log(v)**2,np.log(1-v)**2,
   v[:,None]*z,np.log(v)[:,None]*z,np.log(1-v)[:,None]*z])
 t=np.column_stack((z,extra))
 rows=[]
 for fold in range(2):
  train=x('id')%2==fold
  blind=logistic(f,a,train)
  methods={}
  tr=np.broadcast_to(train[:,None],u.shape).copy();tr[:,32:]=False
  y=(a[:,None]>u)
  g=np.exp(np.log(1-u)*(1-a[:,None])/np.maximum(a[:,None],1e-70))
  for target,score in [(y,'both'),(g,'gumbel')]:
   active=logistic(t,target.ravel(),tr.ravel()).reshape(n,-1)
   methods[score]=active[:,32:]
  for domain in ('text','cpp','json'):
   use=np.array([d['domain']==domain for d in r])&~train
   def batch(y):
    b=y[use].reshape(16,16,-1)
    return b.transpose(1,2,0)
   ys=batch(y[:,32:]);gs=batch(g[:,32:]);as0=batch(a)
   def top(z,k,target=ys):
    order=np.argsort(-batch(z),axis=-1,kind='stable')
    return np.take_along_axis(target,order[:,:,:k],axis=2).sum()/(16*draws)
   for k in (4,8,12):
    gain=dict(random=k*np.mean(a[use]),q=top(q,k),blind=top(blind,k),noise=top(-U,k),
     both=top(methods['both'],k),gumbel=top(methods['gumbel'],k,gs),clair=np.sort(as0,axis=-1)[:,:,-k:].sum()/16,
     clairnoise=top(y[:,32:].astype(int),k),clairg=top(g[:,32:],k,gs))
    rows.append([name,source,domain,fold,.7 if cooling else 1,k,np.mean(a[use]),*gain.values()])
 return rows
with open('rank.csv','w')as f:
 w=csv.writer(f);w.writerow('model,source,domain,fold,T,k,a,random,q,blind,noise,both,gumbel,clair,clairnoise,clairg'.split(','))
 for name in ('smol','qwen'):
  for source in ('lookup','early','late'):
   for cool in (False,True):
    w.writerows(experiment(name,source,cool));f.flush()
