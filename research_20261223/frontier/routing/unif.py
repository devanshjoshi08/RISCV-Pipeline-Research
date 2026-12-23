import numpy as np,csv,math
from pathlib import Path
s=Path('calibration.py').read_text();exec(s[s.index('def logistic'):s.index('def evaluate')])
def evalset(name,stage):
 r=list(csv.DictReader(open(name+('_conf.csv' if stage=='early'else'_late.csv'))))
 assert len(r)==496
 def f(k):return np.repeat(np.array([float(x[k])for x in r]),16)
 u=np.array([float(x['u'+str(j)])for x in r for j in range(16)])
 y=(u<f('a')).astype(float);q=f('q');H=f('entropy')
 reached=np.zeros(len(y),dtype=bool)
 for x in csv.DictReader(open('../../audit/reject_'+name+'_'+stage+'_2_paths.csv')):
  sid,node,k=map(int,[x['request'],x['node'],x['draw']])
  if node>=31:continue
  j=(sid*31+node)*16+k
  assert y[j]==(x['bonus']=='0'and x['token']==r[j//16]['id'])
  reached[j]=True
 base=np.column_stack([np.log(q),np.log(f('rank')),q,H,H*H,f('depth'),q*H])
 noise=np.column_stack([np.log(u),np.log(1-u),u])
 full=np.column_stack([base,noise,np.log(u)*H,u*q,u*np.log(q),u*H])
 out=[]
 for k in range(4):
  test=((f('sid')//2)%4==k)
  scores=[np.full_like(y,y[~test].mean())]
  for x in (base,noise,full):scores.append(logistic(x,y,~test))
  scores.extend([f('a'),y])
  for c in (.1,.25,.4,.5,.6,.75,.9):
   policies=[np.where(a>c,c,y)for a in scores]
   for subset,mask in [('all',test),('visited',test&reached)]:
    out.append((name,stage,k,c,subset,int(mask.sum()),int(y[mask].sum()),*[round(v[mask].sum(),9)for v in policies]))
 return out
with open('unif.csv','w')as f:
 w=csv.writer(f);w.writerow('model,exit,fold,marg,scope,n,accepted,fixed,base,noise,both,clair,oracle'.split(','))
 for name in ('smol','qwen'):
  for stage in ('early','late'):w.writerows(evalset(name,stage))
