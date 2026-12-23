import numpy as np,csv,math
from pathlib import Path
s=Path('calibration.py').read_text();exec(s[s.index('def logistic'):s.index('def evaluate')])
def evalset(name,stage):
 r=list(csv.DictReader(open(name+('_conf.csv' if stage=='early'else'_late.csv'))))
 assert len(r)==496
 def f(k):return np.repeat(np.array([float(x[k])for x in r]),16)
 u=np.array([float(x['u'+str(j)])for x in r for j in range(16)])
 y=(u<f('a')).astype(float);q=f('q');H=f('entropy')
 base=np.column_stack([np.log(q),np.log(f('rank')),q,H,H*H,f('depth'),q*H])
 noise=np.column_stack([np.log(u),np.log(1-u),u])
 full=np.column_stack([base,noise,np.log(u)*H,u*q,u*np.log(q),u*H])
 out=[]
 for k in range(2):
  test=((f('sid')//2)%2==k)
  scores=[q,-H,-u,logistic(base,y,~test),logistic(full,y,~test),f('a'),y]
  # Test cohorts have the same prefix length and internal-node position in four distinct contexts.
  def fold(x):return x[test].reshape(4,2,31,16).transpose(1,2,3,0)
  runs=fold(y);s=np.stack([fold(x) for x in scores])
  order=np.argsort(-s,axis=-1,kind='stable')
  for n in (1,2,3):
   chosen=np.take_along_axis(runs[None,:,:,:,:],order[...,:n],axis=-1)
   for subset,g in [('all',slice(None)),('first',slice(None,3)),('root',slice(None,1))]:
    a=chosen[:,:,g,:,:].sum(axis=(1,2,3,4));v=runs[:,g,:,:]
    out.append((name,stage,k,subset,n,v.size,v.sum(),*[int(x)for x in a]))
 return out
with open('batches.csv','w')as f:
 w=csv.writer(f);w.writerow('model,exit,fold,scope,k,n,accepted,q,entropy,noise,base,both,clair,oracle'.split(','))
 for name in ('smol','qwen'):
  for stage in ('early','late'):w.writerows(evalset(name,stage))
