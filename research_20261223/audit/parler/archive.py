"""Causal input shift and truncation support checks across all archived paths."""
from pathlib import Path
import numpy as np,struct
for top in [0,50]:
 path=Path('../../scratch/parler')/f'reference-{top}.bin'
 with path.open('rb')as f:
  n,T,H,V=struct.unpack('<4i',f.read(16))
  a=np.fromfile(f,dtype=np.dtype([('id','<i4',(n,H)),('s','<f4',(n,H,V))]))
  assert len(a)==T and np.isfinite(a['s']).all()
 x=a['id'];scores=a['s'][:-1]
 active=np.broadcast_to(np.arange(T-1)[:,None,None]>=np.arange(H),x[1:].shape)
 assert (x[0]==1025).all() and np.all((x[1:]==1025)==(~active))
 target=np.take_along_axis(scores,x[1:].clip(max=V-1)[...,None],-1)[...,0]
 cut=np.partition(scores,-50,axis=-1)[...,-50]
 ties=(scores>=cut[...,None]).sum(-1)>50
 print(top,'active',active.sum(),'outside50',((target<cut)&active).sum(),'ties50',(ties&active).sum())
