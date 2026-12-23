import csv,sys
from pathlib import Path
import numpy as np
labels=('smol360_direct','smol_late','qwen_late','smol_early','qwen_early')
def batches(stem):
 data=list(csv.DictReader(open(stem+'.csv')))
 assert len(data)==3072
 log=np.fromfile('work/'+stem+'.ratios',dtype='<f8').reshape(1536,2,256)
 assert np.isfinite(log).all()
 for j,r in enumerate(data):
  assert int(r['row'])==j//2 and float(r['T'])==(1,.7)[j%2]
  q=[float(r['q'+str(i)])for i in range(4)]
  p=[float(r['p'+str(i)])for i in range(4)]
  assert np.max(abs(np.log(np.array(p)/q)-log[j//2,j%2,:4]))<1e-11
 ids=np.arange(1536).reshape(3,32,16).transpose(0,2,1)
 rng=np.random.default_rng(126)
 perm=np.stack([rng.permutation(32)for i in range(3)])
 idx=[ids[j,:,perm[j]].T for j in range(3)]
 # Mix domains in round-robin order, with requests and locations permuted independently.
 mix=np.array([[ids[j,k,rng.permutation(32)]for j in (0,1,2)]for k in range(16)]).transpose(0,2,1)
 for c,temp in enumerate((1,.7)):
  a=np.array([float(r['accept'])for r in data[c::2]])
  bc=np.array([float(r['bc'])for r in data[c::2]])
  for domain,seq in zip(['cpp','json','text','mixed'],idx+[mix]):
   for b in (1,2,4,8,16,32):
    z=np.reshape(seq,(-1,b));l=log[z,c,:]
    y=np.exp(np.minimum(l,0).sum(axis=1))
    j=np.exp(np.minimum(l.sum(axis=1),0))
    assert np.min(j-y)>-1e-13
    if b==1:assert np.array_equal(j,y)
    # Common-random-number estimator for gain; add analytic independent mean.
    pb=np.prod(a[z],axis=1);pi=np.mean(pb)
    mean=np.mean(a[z]);upper=np.mean(np.prod(bc[z],axis=1))
    delta=j-y;gain=np.mean(delta);pj=pi+gain
    se=np.sqrt(np.mean(np.var(delta,axis=1,ddof=1))/delta.size)
    yield stem,temp,domain,b,len(z),mean,pi,np.mean(y),np.mean(j),gain,se,pj,upper,(1+pj)/(1+pi),(1+pj)/(1+mean),*[ (1+c*(1-pi))/(1+c*(1-pj))for c in (.01,.05,.25,1)]
with open(sys.argv[1]if len(sys.argv)>1 else 'aggregate.csv','w')as f:
 out=csv.writer(f)
 out.writerow('pair,T,scope,B,groups,async,all_ind,mean_ind,mean_joint,gain,mc_se,all_joint,bc_bound,sync_gain,sync_vs_async,recovery01,recovery05,recovery25,recovery100'.split(','))
 for label in sys.argv[2:]or labels:out.writerows(batches(label))
