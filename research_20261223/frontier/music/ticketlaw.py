from integer import *
scale=mx.fast.metal_kernel(name='apportion',input_names=['prefix'],output_names=['cdf'],source='''
 uint idx=thread_position_in_grid.x;
 uint d=uint(prefix[idx|2047u]);
 ulong u=ulong(prefix[idx])<<24;
 cdf[idx]=int((u+ulong(d/2))/ulong(d));
''')
def prefix_law(logits,top=0):
 # Operational sampling target is always the integer CDF. Exponential
 # relative weights are rounded to 19 fractional bits before rescaling.
 centered=logits-mx.max(logits,axis=-1,keepdims=True)
 a=mx.round(mx.exp(centered)*524288.0).astype(mx.int32)
 if top:
  threshold=mx.partition(logits,V-top,axis=-1)[...,V-top:V-top+1]
  a=mx.where(logits>=threshold,a,0)
 return mx.cumsum(a,axis=-1)
def ticket_law(logits,top=0):
 c=prefix_law(logits,top)
 return scale(inputs=[c],grid=(c.size,1,1),threadgroup=(256,1,1),output_shapes=[c.shape],output_dtypes=[mx.int32])[0]
fastpick=mx.fast.metal_kernel(name='ticketPick',input_names=['prefix','u'],output_names=['out'],source="""
 uint h=thread_position_in_grid.x;
 uint den=uint(prefix[h*2048+2047]);
 ulong goal=ulong(u[h]+1)*ulong(den)-ulong(den/2);
 uint cutoff=uint((goal+0xfffffful)>>24);
 uint x=0;
 for(uint k=1024;k;k>>=1)if(uint(prefix[h*2048+x+k-1])<cutoff)x+=k;
 out[h]=int(x);
""")
def direct_ticket(c,u):
 return fastpick(inputs=[c,u],grid=(H,1,1),threadgroup=(H,1,1),output_shapes=[(1,H)],output_dtypes=[mx.int32])[0]
def test():
 m=Model()
 out=csv.writer(sys.stdout)
 out.writerow(['top','width','tokens','tv_mean','tv_max','outside','argmax_diff','cdf_mismatch','kv_mismatch'])
 for k in [0,50]:
  fn=kernel(m,law=lambda y:y);sample=kernel(m,law=lambda y:ticket_law(y,k))
  contexts=inputs() if not k else np.concatenate([inputs()[:1],load('k50','ids')])
  for lane in [3,7,11]:
   x=mx.array(contexts[:,lane]);pc=padded(m,x[:16])
   y,ck=sample(x[16:20],offset(16),pc)
   mx.eval(y,ck)
   for w in [1,2,4]:
    state=pc;raw=[];quant=[]
    for j in range(4//w):
     z,st=fn(x[16+j*w:16+(j+1)*w],offset(16+j*w),state)
     q,state=sample(x[16+j*w:16+(j+1)*w],offset(16+j*w),state)
     raw.append(z);quant.append(q)
    s=mx.concatenate(raw);cdf=mx.concatenate(quant)
    mx.eval(cdf,state,s)
    v=np.asarray(s).astype('d');a=np.asarray(cdf)
    wts=np.exp(v-v.max(-1,keepdims=True))
    if k:wts[v<np.partition(v,-k,axis=-1)[...,-k:-k+1]]=0.
    p=wts/wts.sum(-1,keepdims=True)
    measured=np.diff(a,axis=-1,prepend=0)/TICKET
    assert np.all(measured>=0)and np.all(a[...,-1]==TICKET)
    tv=np.abs(measured-p).sum(-1)/2
    outside=np.count_nonzero(measured[wts==0])
    diff=np.count_nonzero(np.asarray(y)!=a)
    kv=sum((np.asarray(u)[:,:,:20]!=np.asarray(v)[:,:,:20]).sum()for r,t in zip(state,ck)for u,v in zip(r,t))
    out.writerow([k,w,a.size,tv.mean(),tv.max(),outside,(measured.argmax(-1)!=p.argmax(-1)).sum(),diff,kv])
    assert not outside
    if w==2:assert not diff and not kv
if __name__=='__main__':test()
