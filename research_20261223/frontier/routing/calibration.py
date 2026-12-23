import numpy as np,csv,math
from pathlib import Path
def logistic(x,y,train):
 a=x[train];z=y[train]
 mean=a.mean(axis=0);scale=a.std(axis=0)
 v=np.column_stack((np.ones(len(y)),(x-mean)/(scale+1e-8)))
 a=v[train]
 coef=np.zeros(v.shape[1]);reg=np.eye(len(coef))*8.;reg[0,0]=0
 def predict(m):return 1/(1+np.exp(np.clip(-(m@coef),-100,100)))
 for i in range(15):
  p=predict(a)
  step=np.linalg.solve((a.T*(p*(1-p)))@a+reg,a.T@(z-p)-reg@coef)
  coef+=step
  if abs(step).max()<1e-7:break
 return predict(v)
def evaluate(name):
 r=list(csv.DictReader(open(name+'_conf.csv')))
 assert len(r)==496
 def f(k):return np.repeat(np.array([float(x[k])for x in r]),16)
 u=np.array([float(x['u'+str(j)])for x in r for j in range(16)])
 y=(u<f('a')).astype(float);q=f('q');H=f('entropy')
 reached=np.zeros(len(y),dtype=bool)
 for x in csv.DictReader(open('../../audit/reject_'+name+'_early_2_paths.csv')):
  sid,node,k=map(int,[x['request'],x['node'],x['draw']])
  if node>=31:continue
  j=(sid*31+node)*16+k
  assert y[j]==(x['bonus']=='0'and x['token']==r[j//16]['id'])
  reached[j]=True
 base=np.column_stack([np.log(u),np.log(1-u),np.log(q),np.log(f('rank')),q,H,H*H,np.log(u)*H,u*q,f('depth')])
 pred=[]
 for k in range(4):
  test=((f('sid')//2)%4==k)
  p=logistic(base,y,~test)
  for kind in ('full','sparse'):
   for d in (1,2,3,4):
    frac=d/5
    l=np.log(f(kind+str(d))/q)
    extra=np.column_stack([l,l*l,l*np.log(u),l*H,l*np.log(q),np.maximum(l-np.log(u),0)])
    g=logistic(np.column_stack((base,extra)),y,~test)
    for c in (.1,.25,.5,.75,.9):
     burn=1+c
     fixed=np.full_like(y,burn)if y[~test].mean()>=c else 1+y
     def late(stash):
      saving=c*(1-frac)-g*(1-frac*stash)
      delta=c*(1-frac)-y*(1-frac*stash)
      blind=np.where(p<c,1+y,burn-np.where(saving>0,delta,0))
      ix=np.minimum(9,np.floor(p*10).astype(int))
      z=np.bincount(ix[~test],np.maximum(saving[~test],0),minlength=10)/(1+np.bincount(ix[~test],minlength=10))
      adapt=np.where(p<c-z[ix],1+y,burn-np.where(saving>0,delta,0))
      return blind,adapt
     keep,option=late(1);forget,reset=late(0)
     methods=[fixed,np.where(p<c,1+y,burn),keep,option,forget,reset,np.where(g<c,1+y,burn),1+y*c]
     for subset,mask in [('all',test),('visited',test&reached)]:
      pred.append((name,kind,d,k,c,subset,int(mask.sum()),*[int(x[mask].sum())for x in [y,y==(p>.5),y==(g>.5)]],*[round(x[mask].sum(),8)for x in methods]))
 return pred
with open('calibration.csv','w')as f:
 w=csv.writer(f);w.writerow('model,kind,stage,fold,marg,scope,n,positive,early,late,fixed,before,kept,option,forgot,reset,upfront,oracle'.split(','))
 for name in ('smol','qwen'):w.writerows(evaluate(name))
