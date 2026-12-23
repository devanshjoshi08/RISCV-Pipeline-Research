"""Fixed-duration restricted Parler decoder. Inputs come from transfer/."""
from port9 import *
import numpy as np
import csv,sys,struct
S=Path('../../scratch/parler')
D,K,A,L,MAX,VOICE,BOS=1024,64,16,14,80,24,1025
def histories(top):
 with (S/f'history-{top}.bin').open('rb')as f:
  assert struct.unpack('<4i',f.read(16))==(24,88,H,V)
  rows=[np.full((24,H),BOS,dtype='i')]
  for i in range(88):
   rows.append(np.fromfile(f,'<i4',24*H).reshape(24,H))
   f.seek(24*8,1)
  return np.stack(rows)
def reference(top,lane,n):
 with (S/f'reference-{top}.bin').open('rb')as f:
  assert struct.unpack('<4i',f.read(16))==(24,88,H,V)
  xs=[];p=[]
  for i in range(n):
   xs.append(np.fromfile(f,'<i4',24*H).reshape(24,H)[lane])
   p.append(np.fromfile(f,'<f4',24*H*V).reshape(24,H,V)[lane])
  return np.stack(xs),np.stack(p)
class Nine:
 def __init__(self):
  registry={}
  for line in (S/'weights.tsv').read_text().splitlines():
   k,a,n=line.split()
   registry[k]=int(a),int(n)
  def read(k,n=None):
   a,length=registry[k];n=n or length
   assert 0<n<=length
   x=mx.array(np.fromfile(S/'model.safetensors',dtype='<f4',count=n,offset=a).astype('f2'))
   return x.reshape(-1,D)if n>D else x
  self.conditions=[]
  with (S/'cond.bin').open('rb')as f:
   assert int.from_bytes(f.read(4),'little')==24
   for _ in range(24):
    p,v=struct.unpack('<ii',f.read(8))
    assert p+52<=MAX and v<=VOICE
    self.conditions.append(tuple(mx.array(np.fromfile(f,'<f4',n*D).reshape(n,D).astype('f2'))for n in (p,v)))
  key='decoder.model.decoder.'
  self.pos=read(key+'embed_positions.weights',MAX*D)
  self.emb=mx.concatenate([read(key+f'embed_tokens.{h}.weight',(BOS+1)*D)for h in range(H)])
  self.off=mx.arange(H)*(BOS+1)
  self.head=mx.concatenate([read(f'decoder.lm_heads.{h}.weight',V*D)for h in range(H)])
  def norm(k):return read(k+'.weight'),read(k+'.bias')
  self.end=norm(key+'layer_norm')
  self.layers=[]
  for i in range(L):
   s=key+f'layers.{i}.'
   def mat(suffix):return read(s+suffix+'.weight')
   def qkv(prefix,letters):
    return mx.concatenate([mat(prefix+'.'+h+'_proj')for h in letters])
   self.layers.append((norm(s+'self_attn_layer_norm'),qkv('self_attn','qkv'),mat('self_attn.out_proj'),
      norm(s+'encoder_attn_layer_norm'),mat('encoder_attn.q_proj'),qkv('encoder_attn','kv'),mat('encoder_attn.out_proj'),
      norm(s+'final_layer_norm'),mat('fc1'),mat('fc2')))
  mx.eval(self.layers,self.conditions,self.pos,self.emb,self.off,self.head,self.end)
 def embed(self,ids):return mx.sum(self.emb[ids+self.off],axis=1)
 def body(self,x,offset,kv,enc,mask):
  n=x.shape[0];ix=mx.arange(n)+offset
  x=x+self.pos[ix]
  causal=mx.arange(MAX)[None,:]<=ix[:,None]
  cache=[]
  for row,(kc,vc),(ek,ev) in zip(self.layers,kv,enc):
   sn,sw,so,cn,cq,_,co,fn,f1,f2=row
   def norm(x,w):return mx.fast.layer_norm(x,*w,eps=1e-5)
   def att(q,k,v,a):
    return mx.fast.scaled_dot_product_attention(q,k,v,scale=.125,mask=a).transpose(0,2,1,3).reshape(n,D)
   qkv=norm(x,sn)@sw.T
   q,k,v=mx.split(qkv.reshape(n,3,A,K).transpose(1,2,0,3),3,axis=0)
   k=mx.slice_update(kc,k,offset,axes=[2])
   v=mx.slice_update(vc,v,offset,axes=[2])
   cache.append((k,v))
   x=x+att(q,k,v,causal)@so.T
   q=(norm(x,cn)@cq.T).reshape(1,n,A,K).transpose(0,2,1,3)
   x=x+att(q,ek,ev,mask)@co.T
   z=norm(x,fn)@f1.T
   x=x+(.5*z*(1+mx.erf(z*.7071067811865476)))@f2.T
  return (norm(x,self.end)@self.head.T).reshape(n,H,V).astype(mx.float32),cache
 def init(self,lane,ids):
  prompt,voice=self.conditions[lane]
  length=voice.shape[0]
  voice=mx.pad(voice,[(0,VOICE-length),(0,0)])
  mask=mx.arange(VOICE)[None,:]<length
  enc=[];kv=[]
  for row in self.layers:
   y=voice@row[5].T
   enc.append(tuple(mx.split(y.reshape(VOICE,2,A,K).transpose(1,2,0,3),2,axis=0)))
   kv.append((mx.zeros((1,A,MAX,K),mx.float16),mx.zeros((1,A,MAX,K),mx.float16)))
  x=mx.concatenate([prompt,self.embed(mx.array(ids))])
  y,pc=self.body(x,mx.array([0]),kv,enc,mask)
  mx.eval(y,pc,enc,mask)
  return y[prompt.shape[0]:],pc,x.shape[0],(enc,mask)
 def kernel(self,law):
  @mx.compile
  def fn(ids,offset,cache,enc,mask):
   y,k=self.body(self.embed(ids),offset,cache,enc,mask)
   return law(y),k
  return fn
scale=mx.fast.metal_kernel(name='apportionNine',input_names=['prefix'],output_names=['cdf'],source="""
 uint idx=thread_position_in_grid.x;
 uint d=uint(prefix[idx|1023u]);
 ulong u=ulong(prefix[idx])<<24;
 cdf[idx]=int((u+ulong(d/2))/ulong(d));
""")
def prefix_law(logits,top=0):
 y=logits-logits.max(-1,keepdims=True)
 a=mx.round(mx.exp(y)*524288.0).astype(mx.int32)
 if top:
  cutoff=mx.partition(logits,V-top,axis=-1)[...,V-top:V-top+1]
  a=mx.where(logits>=cutoff,a,0)
 return mx.cumsum(a,axis=-1)
def cdf(logits,top=0):
 c=prefix_law(logits,top)
 return scale(inputs=[c],grid=(c.size,1,1),threadgroup=(256,1,1),output_shapes=[c.shape],output_dtypes=[mx.int32])[0]
def offset(t):return mx.array([int(t)],dtype=mx.int32)
def test():
 m=Nine();out=csv.writer(sys.stdout)
 out.writerow(['top','lane','width','mae_fp32','avg_tv','max_tv','top1','cdf_diffs','kv_diffs','outside'])
 for top in (0,50):
  fn=m.kernel(lambda y:cdf(y,top))
  archive=histories(top)
  for lane in (7,9,14,19):
   a,r=reference(top,lane,24);assert np.array_equal(a,archive[:24,lane])
   raw=mx.array(a)
   y,_,_,_=m.init(lane,a)
   p,pc,t,enc=m.init(lane,a[:16])
   ref,rc=fn(raw[16:20],offset(t),pc,*enc)
   mx.eval(ref,rc)
   v=np.asarray(y).astype('d')
   def distribution(z):
    w=np.exp(z-z.max(-1,keepdims=True))
    if top:w[z<np.partition(z,-top,axis=-1)[...,-top:-top+1]]=0.
    return w/w.sum(-1,keepdims=True)
   f=distribution(r.astype('d'));d=distribution(v)
   tv=np.abs(f-d).sum(-1)/2
   quant=np.asarray(cdf(y,top))
   outside=np.count_nonzero(np.diff(quant,axis=-1,prepend=0)[d==0])
   assert not outside
   for w in [1,2,4]:
    state=pc;vals=[]
    for j in range(4//w):
     z,state=fn(raw[16+j*w:16+(j+1)*w],offset(t+j*w),state,*enc);vals.append(z)
    c=mx.concatenate(vals);mx.eval(c,state)
    errors=np.count_nonzero(np.asarray(c)!=np.asarray(ref))
    kv=sum(np.count_nonzero(np.asarray(u)[:,:,:t+4]!=np.asarray(vv)[:,:,:t+4])for a,b in zip(state,rc)for u,vv in zip(a,b))
    out.writerow([top,lane,w,np.abs(v-r).mean(),tv.mean(),tv.max(),(v.argmax(-1)!=r.argmax(-1)).sum(),errors,kv,outside])
    if w==2:assert not errors and not kv
if __name__=='__main__':test()
