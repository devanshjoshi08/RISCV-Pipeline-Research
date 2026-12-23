from pathlib import Path
import csv, struct
import numpy as np
T,B,H,V=40,32,8,2048
variants=['early','late','w4','w6','w8']
def load(tag,q):
 path=Path('work')/f'{tag}.{q}'
 with path.open('rb') as f:
  assert struct.unpack('<5i',f.read(20))==(T,B,H,V,50 if tag=='k50' else 0)
  dt='<i4' if q=='ids' else '<f4'
  return np.fromfile(f,dt).reshape((T,B,H) if q=='ids' else (T,B,H,V))
def probs(tag,q):
 s=load(tag,q+'.logits')
 assert np.isfinite(s).all()
 if tag=='k50':
  c=np.partition(s,-50,axis=-1)[...,-50:]
  s[s<c.min(-1,keepdims=True)]=-np.inf
 p=np.exp(s.astype('d')-s.max(-1,keepdims=True))
 return p/p.sum(-1,keepdims=True)
def survival(r):
 # r = q/p at each observed target output. Prefixes reversed onto target support.
 a=np.log(np.minimum(1,r)).sum(-1)
 b=np.log(r).sum(-1)
 return np.stack([np.exp(np.cumsum(a,0)),np.exp(np.cumsum(np.minimum(0,b),0)),np.exp(np.minimum.accumulate(np.minimum(0,np.cumsum(b,0)),0))])
def two(s):
 return (s.mean(),s.std(ddof=1)/np.sqrt(s.size))
def evaluate():
 with open('path.csv','w')as f,open('row.csv','w')as g,open('segments.csv','w')as h:
  out=csv.writer(f);rows=csv.writer(g);pieces=csv.writer(h)
  out.writerow(['panel','draft','d','ind','joint','bv','progress_ind','progress_joint','progress_bv','extra_joint','se_joint','extra_bv','se_bv','break_even_ind','break_even_joint','break_even_bv'])
  rows.writerow(['panel','draft','head_accept','all_ind_exact','all_joint_mc','all_joint_mc_se','avg_tv_sum','drawoverhead_union','head_outside','all_positive','mean_entropy_p','p_max'])
  pieces.writerow(['panel','draft','lane','start','d','ind','joint','bv'])
  for tag in ['run','k50']:
   p=probs(tag,'p');ids=load(tag,'ids')
   for t in range(4):
    assert np.all((ids[t]==V)==(np.arange(H)//2>t))
   p=p[8:];ids=ids[8:]
   idx=ids[...,None]
   py=np.take_along_axis(p,idx,-1)[...,0]
   assert py.min()>0
   for qname in variants:
    q=probs(tag,qname)[8:]
    r=np.take_along_axis(q,idx,-1)[...,0]/py
    with np.errstate(divide='ignore'):
     s=np.stack([survival(r[t:t+8]) for t in range(0,32,8)],axis=2)
    assert np.all(s[1]+1e-12>=s[0]) and np.all(s[2]+1e-12>=s[1])
    for i in range(B):
     for t in range(4):
      for d in range(8):
       pieces.writerow([tag,qname,i,t*8+8,d+1,*s[:,d,t,i]])
    a=1+s.cumsum(1)
    w=a.mean(2)
    for d in range(8):
     e1=two(w[1,d]-w[0,d])
     e2=two(w[2,d]-w[1,d])
     ea=w[:,d].mean(-1)
     out.writerow([tag,qname,d+1,*s[:,d].mean((1,2)),*ea,*e1,*e2,*((ea-1)/(d+1))])
    # Forward verification on these same observed contexts, fresh q samples.
    rng=np.random.default_rng(77191)
    ov=np.minimum(p,q).sum(-1)
    tv=np.sum(1-ov,-1)
    K=256
    test=np.ones((32,B,H,K))
    for t in range(32):
     for i in range(B):
      for j in range(H):
       x=q[t,i,j].cumsum().searchsorted(rng.random(K))
       test[t,i,j]=p[t,i,j,x]/q[t,i,j,x]
    joint=np.minimum(1,test.prod(2))
    indep=ov.prod(2)
    # E[draws | failure] = c / (1 - joint accept), total per requested decision = c
    union=np.minimum(1,tv)
    entropy=-(p*np.log(np.maximum(1e-80,p))).sum(-1)
    rows.writerow([tag,qname,ov.mean(),indep.mean(),joint.mean(),np.sqrt(joint.var(-1,ddof=1).sum()/K)/tv.size,tv.mean(),union.mean(),np.mean(r==0),np.all(r>0,-1).mean(),entropy.mean(),p.max(-1).mean()])
    print(tag,qname,indep.mean(),joint.mean(),w[:,7].mean(-1),flush=True)
if __name__=='__main__':evaluate()
