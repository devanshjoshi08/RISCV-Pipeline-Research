import numpy as np,csv
from pathlib import Path
reg={}
for line in Path('work/weights.tsv').read_text().splitlines():
 name,path,pos,n=line.split()
 reg[name]=path,int(pos),int(n)
rng=np.random.default_rng(17399)
with open('axes.csv','w')as f,open('work/axes','wb')as g:
 w=csv.writer(f);w.writerow(['head','pc1','pc4','pc16','max_abs'])
 for h in range(8):
  path,pos,n=reg[f'decoder.model.decoder.embed_tokens.{h}.weight']
  x=np.fromfile(path,dtype='<f2',count=n,offset=pos).reshape(-1,1024)[:2048].astype('f')
  x-=x.mean(0)
  y=rng.normal(size=(1024,32)).astype('f')
  for j in range(5):y=np.linalg.qr(x.T@(x@y)).Q
  u,s,v=np.linalg.svd(x@y,full_matrices=False)
  u=u[:,:16]*s[:16]
  exp=(u*u).sum(0).cumsum()/(x*x).sum()
  w.writerow([h,*exp[[0,3,15]],np.max(np.abs(u))])
  u*=np.sign(u[np.abs(u).argmax(0),np.arange(16)])
  np.argsort(u[:,0],kind='stable').astype('<i4').tofile(g)
  np.rint(u*(127/np.abs(u).max())).astype('i1').tofile(g)
# Recursively split at a balanced principal hyperplane. A static tree of
# 2048 leaves is represented solely by the leaf permutation.
with open('work/hierarchy','wb')as f:
 for h in range(8):
  path,pos,n=reg[f'decoder.model.decoder.embed_tokens.{h}.weight']
  x=np.fromfile(path,dtype='<f2',count=n,offset=pos).reshape(-1,1024)[:2048].astype('f')
  def split(ids):
   if len(ids)<=2:return ids
   u=x[ids]-x[ids].mean(0)
   z=u[0]-u[-1]
   for _ in range(5):
    z=u.T@(u@z);z/=max(float(np.linalg.norm(z)),1e-20)
   p=ids[np.argsort(u@z,kind='stable')];m=len(p)//2
   return np.concatenate([split(p[:m]),split(p[m:])])
  split(np.arange(2048)).astype('<i4').tofile(f)
