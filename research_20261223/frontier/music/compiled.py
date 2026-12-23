from tickets import *
from functools import partial
MAX=64
def valid_cdf(logits):
 # Normalize prefix by final prefix before rounding to avoid out-of-range
 # terminal values in compiled MLX graphs. Four spare tickets absorb FP ulps.
 cp=mx.cummax(mx.cumsum(mx.softmax(logits,axis=-1),axis=-1),axis=-1)
 cut=mx.round((cp[...,:-1]/cp[...,-1:])*(TICKET-4)).astype(mx.int32)
 return mx.concatenate([cut,mx.full((*cp.shape[:-1],1),TICKET,dtype=mx.int32)],axis=-1)
def kernel(m,q=None,b=0,law=valid_cdf):
 @mx.compile
 def fn(ids,offset,cache):
  width=ids.shape[0]
  ix=mx.arange(width)+offset
  mask=mx.arange(MAX)[None,:]<=ix[:,None]
  x=mx.sum(m.emb[ids+m.off],axis=1)+m.pos[ix]
  next_kv=[]
  if b:
   blocks=q
   def mat(x,w):return mx.quantized_matmul(x,w[0],scales=w[1],biases=w[2],group_size=64,bits=b)
  else:
   blocks=m.blocks
   def mat(x,w):return x@w.T
  for (kc,vc),(n1,n2,w)in zip(cache,blocks):
   a=mat(mx.fast.layer_norm(x,*n1,eps=1e-5),w[0])
   query,key,val=mx.split(a.reshape(width,3,A,K).transpose(1,2,0,3),3,axis=0)
   key=mx.slice_update(kc,key,offset,axes=[2])
   val=mx.slice_update(vc,val,offset,axes=[2])
   next_kv.append((key,val))
   att=mx.fast.scaled_dot_product_attention(query,key,val,scale=.125,mask=mask)
   x=x+mat(att.transpose(0,2,1,3).reshape(width,D),w[1])
   z=mat(mx.fast.layer_norm(x,*n2,eps=1e-5),w[2])
   x=x+mat(.5*z*(1+mx.erf(z*.7071067811865476)),w[3])
  logits=m.logits(x[-1:]if b else x)
  return law(logits),next_kv
 return fn
def padded(net,x,q=None,b=0):
 kv=prefill(net,x,q,b)
 def pad(c):return mx.pad(c,[(0,0),(0,0),(0,MAX-x.shape[0]),(0,0)])
 z=[(pad(k),pad(v))for k,v in kv]
 mx.eval(z)
 return z
def offset(t):
 return mx.array([t],dtype=mx.int32)
def bench():
 net=Model();a=inputs()
 sys.stdout.write('b,w,n,ms,avg_ms,mismatch,cache_mismatch\n')
 for b in [0,6,8]:
  q=net.quant(b) if b else None
  fn=kernel(net,q,b)
  x=mx.array(a[:,0])
  base=padded(net,x[:16],q,b)
  for w in ([1,2]if b else [1,2,3,5,9]):
   times=[]
   for _ in range(3):
    r=perf_counter()
    c=base
    for j in range(16):
     y,c=fn(x[16+j:16+j+w],offset(16+j),c)
     mx.async_eval(y,c)
    mx.eval(y,c)
    times.append((perf_counter()-r)*1e3/16)
   miss=kv=-1
   if not b:
    p=base;ys=[]
    for j in range(w):
     y,p=fn(mx.concatenate([x[16+j:17+j],mx.full((w-1,H),V,dtype=mx.int32)])if w>1 else x[16+j:17+j],offset(16+j),p)
     ys.append(y[:1])
    allcuts=mx.concatenate(ys)
    y,c=fn(x[16:16+w],offset(16),base)
    mx.eval(y,c,allcuts,p)
    miss=(np.asarray(y)!=np.asarray(allcuts)).sum()
    kv=sum((np.asarray(u)[:,:,:16+w]!=np.asarray(v)[:,:,:16+w]).sum()for usu,vsv in zip(c,p)for u,v in zip(usu,vsv))
   print(b,w,16,min(times[1:]),np.mean(times[1:]),miss,kv,sep=',',flush=True)
  del fn,q
if __name__=='__main__':bench()
