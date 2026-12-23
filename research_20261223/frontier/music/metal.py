import mlx.core as mx
from pathlib import Path
import numpy as np
from time import perf_counter
from analyse import load,H,V
D,A,K,L,F=1024,16,64,24,4096
class Model:
 def __init__(self):
  reg={}
  for line in Path('work/weights.tsv').read_text().splitlines():
   name,path,pos,n=line.split()
   reg[name]=path,int(pos),int(n)
  def read(key,w=D):
   path,pos,n=reg[key]
   v=mx.array(np.fromfile(path,dtype='<f2',count=n,offset=pos))
   return v if n==D else v.reshape(-1,w)
  s='decoder.model.decoder.'
  self.pos=read(s+'embed_positions.weights')
  self.emb=mx.concatenate([read(s+f'embed_tokens.{i}.weight') for i in range(H)])
  self.off=mx.arange(H)*(V+1)
  self.head=mx.concatenate([read(f'decoder.lm_heads.{i}.weight')for i in range(H)])
  self.end=read(s+'layer_norm.weight'),read(s+'layer_norm.bias')
  self.blocks=[]
  for i in range(L):
   prefix=s+f'layers.{i}.'
   def norm(tag):
    return tuple(read(prefix+tag+'_layer_norm.'+x)for x in ('weight','bias'))
   qkv=mx.concatenate([read(prefix+'self_attn.'+q+'_proj.weight') for q in 'qkv'])
   w=(qkv,read(prefix+'self_attn.out_proj.weight'),read(prefix+'fc1.weight'),read(prefix+'fc2.weight',F))
   self.blocks.append((norm('self_attn'),norm('final'),w))
  mx.eval(self.blocks,self.end,self.head,self.pos,self.emb,self.off)
 def quant(self,bits):
  q=[]
  for n1,n2,w in self.blocks:
   q.append((n1,n2,tuple(mx.quantize(x,group_size=64,bits=bits)for x in w)))
  mx.eval(q)
  return q
 def embed(self,ids,t):
  n=ids.shape[0]
  return mx.sum(self.emb[ids+self.off],axis=1)+self.pos[t:t+n]
 def logits(self,x):
  z=mx.fast.layer_norm(x,*self.end,eps=1e-5)
  return (z@self.head.T).reshape(-1,H,V).astype(mx.float32)
 def body(self,x,cache,blocks=None,bits=0,start=0,stop=L,static=0):
  if blocks is None:blocks=self.blocks
  if bits:
   def mat(x,w):return mx.quantized_matmul(x,w[0],scales=w[1],biases=w[2],group_size=64,bits=bits)
  else:
   def mat(x,w):return x@w.T
  n=x.shape[0]
  if static:
   t=cache[start][0].shape[2]if cache[start]else 0
   mask=mx.arange(static)[None,:]<=mx.arange(t,t+n)[:,None]
   pad=mx.zeros((1,A,static-t-n,K),dtype=x.dtype)
  for i in range(start,stop):
   n1,n2,w=blocks[i]
   qkv=mat(mx.fast.layer_norm(x,*n1,eps=1e-5),w[0]).reshape(n,3,A,K).transpose(1,2,0,3)
   q,k,v=mx.split(qkv,3,axis=0)
   if cache[i] is not None:
    kc,vc=cache[i]
    k=mx.concatenate([kc,k],axis=2)
    v=mx.concatenate([vc,v],axis=2)
   cache[i]=k,v
   if static:
    k=mx.concatenate([k,pad],axis=2);v=mx.concatenate([v,pad],axis=2)
   att=mx.fast.scaled_dot_product_attention(q,k,v,scale=.125,mask=mask if static else ('causal' if n>1 else None))
   x=x+mat(att.transpose(0,2,1,3).reshape(n,D),w[1])
   y=mat(mx.fast.layer_norm(x,*n2,eps=1e-5),w[2])
   x=x+mat(.5*y*(1+mx.erf(y*.7071067811865476)),w[3])
  return x
 def fixed(self,ids,t,cache,width,static=64):
  n=ids.shape[0]; assert 0<n<=width
  if n<width:ids=mx.concatenate([ids,mx.full((width-n,H),V,dtype=ids.dtype)])
  z=self.logits(self.body(self.embed(ids,t),cache,static=static))
  if n<width:trim(cache,t+n)
  return z[:n]
 def call(self,ids,t,cache,blocks=None,bits=0):
  return self.logits(self.body(self.embed(ids,t),cache,blocks,bits))
def trim(cache,n):
 for i,(k,v)in enumerate(cache):cache[i]=(k[:,:,:n],v[:,:,:n])
def inputs():
 return np.concatenate([np.full((1,32,H),V,'i'),load('run','ids')],axis=0)
def prefill(net,prefix,blocks=None,bits=0):
 cache=[None]*L
 net.body(net.embed(prefix,0),cache,blocks,bits)
 mx.eval(cache)
 return cache
def probe():
 print(mx.device_info(),flush=True)
 m=Model()
 ref=load('run','p.logits')[:,0]
 a=mx.array(inputs()[:40,0])
 p=m.call(a,0,[None]*L)
 mx.eval(p)
 diff=np.abs(np.asarray(p)-ref)
 print('reference-vs-fp16',diff.max(),diff.mean(),np.mean(np.asarray(p).argmax(-1)!=ref.argmax(-1)),flush=True)
 for b in [0,8,6,4]:
  blocks=m.quant(b)if b else None
  base=prefill(m,a[:24],blocks,b)
  r=m.call(a[:40],0,[None]*L,blocks,b)
  mx.eval(r)
  print('b',b,'diff',np.abs(np.asarray(r)-ref).mean(),flush=True)
  for n in [1,2,3,5,9]:
   x=a[24:24+n]
   z=[]
   for _ in range(7):
    cache=base.copy();t=perf_counter()
    y=m.call(x,24,cache,blocks,b)
    mx.eval(y,cache)
    z.append((perf_counter()-t)*1e3)
   print('b',b,'n',n,'median_ms',np.median(z[2:]),'diff',np.abs(np.asarray(r)[24:24+n]-np.asarray(y)).mean(),flush=True)
if __name__=='__main__':probe()
