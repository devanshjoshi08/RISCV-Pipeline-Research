"""Check only positions that can issue a new code and apply EOS eligibility separately."""
from check import *
def mask(path):
 with path.open('rb')as fbin:
  n,T,H,V=struct.unpack('<4i',fbin.read(16))
  dt=np.dtype([('input','<i4',(n,H)),('logits','<f4',(n,H,V))])
  data=np.fromfile(fbin,dtype=dt,count=T)
 xx=torch.tensor(data['input'].copy(),dtype=torch.long);yy=torch.tensor(data['logits'].copy())
 active=torch.arange(T)[:,None]>=torch.arange(H)[None,:]
 permit=torch.arange(H)[None,:]==0
 for i in range(4):
  a,b,_=condition[i]
  full=forward(a,b,xx[:,i])
  probs=full.double().softmax(-1)
  eos=probs[...,V]
  oldset=yy[:,i].topk(50,dim=-1).indices.sort(-1).values
  newset=full[...,:V].topk(50,dim=-1).indices.sort(-1).values
  difference=(oldset!=newset).any(-1)
  strict=(full.topk(50,dim=-1).indices>=V).any(-1)
  vals=full[...,:V].double()
  cut=vals.topk(50,dim=-1).values[...,-1:]
  known=yy[:,i].double();cut2=known.topk(50,dim=-1).values[...,-1:]
  tv=((vals.masked_fill(vals<cut,-torch.inf).softmax(-1)-known.masked_fill(known<cut2,-torch.inf).softmax(-1)).abs().sum(-1))*.5
  member=(yy[:-1,i].gather(-1,xx[1:,i].clamp(max=V-1).unsqueeze(-1)).squeeze(-1)>=cut2[:-1].squeeze(-1))
  print(i,'EOS1e-4',torch.nonzero((eos>=1.e-4)&active).tolist()[:25],
   'EOSmax',float(eos[active].max()),'head0max',float(eos[active&permit].max()),
   'unusedmassmax',float(probs[...,V+1:].sum(-1)[active].max()),
   'anyextra50',int((strict&active).sum()),
   'changed50',int((difference&active).sum()),
   'tv50max',float(tv[active].max()),'tv50mean',float(tv[active].mean()),
   'outside50',int((~member&active[:-1]).sum()))
for f in ['reference-50.bin','reference-0.bin']:
 print(f)
 mask(root/f)
