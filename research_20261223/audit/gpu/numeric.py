from bench import *
def verify(lane,fn,m,x):
 pre=mx.array(x[:16,lane]);kv=padded(m,pre);one=kv;dense=kv
 prior=valid_cdf(m.logits(m.body(m.embed(pre,0),[None]*L)[-1:]))
 seed=891377+1033*lane;rng=np.random.default_rng(seed)
 rt=rng.integers(1<<32,size=(32,4,64),dtype='u4');random=mx.array(rt)
 init=np.zeros(48,'i');init[1]=3;init[3]=32
 slots=init[16:].reshape(4,8)
 pp=np.asarray(prior)
 draws=rng.integers(TICKET,size=(4,H))
 for h in range(H):slots[:,h]=np.searchsorted(pp[0,h],draws[:,h],side='right')
 prev=mx.array(np.tile(pp,(4,1,1)))
 inp=mx.array(np.concatenate([x[16:17,lane],slots[:3]]));state=mx.array(init);noise=mx.ones((1,))
 blank=mx.full((1,H),V,dtype=mx.int32)
 pos=0;actual=[];counters=[0,0,0];TV=[];calls=[];cuts=[]
 while pos<32:
  target,kv=fn(inp,state[:1]+16,kv)
  new,nextstate,h,t=wave(state,prev,target,random,noise,1,0)
  mx.eval(new,nextstate,h,t,state,inp,prev,target,kv)
  n=min(4,32-pos)
  s=np.asarray(nextstate);cnt=s[0]-pos
  assert 1<=cnt<=n
  actual.extend(np.asarray(t)[:cnt].copy())
  row=np.asarray(target);assert (np.diff(row,axis=-1,prepend=0)>=0).all() and (row[:,:,-1]==TICKET).all()
  if 'inspect' in globals():inspect(np.asarray(state),np.asarray(prev),row,rt[int(np.asarray(state)[2])],np.asarray(h),np.asarray(t))
  tmp=dense
  for i in range(n):
   test,tmp=fn(mx.concatenate([inp[i:i+1],blank]),offset(16+pos+i),tmp)
   if i<cnt:
    a,one=fn(inp[i:i+1],offset(16+pos+i),one)
    cuts.append(a)
   calls.append((test,target[i:i+1]))
   if i==cnt-1:dense=tmp
  state,inp,prev=nextstate,new,target
  pos=int(s[0])
 mx.eval(dense,one,[v for pair in calls for v in pair],cuts)
 for test,original in calls:
  assert np.array_equal(np.asarray(test)[0],np.asarray(original)[0]);counters[0]+=1
 for a,b in zip(dense,kv):
  for i,j in zip(a,b):
   assert np.array_equal(np.asarray(i)[:,:,:48],np.asarray(j)[:,:,:48])
 for a in cuts:assert (np.diff(np.asarray(a),axis=-1,prepend=0)>=0).all()
 # Rebuild the actual prefix conditioned on emitted IDs to compare terminal CDF arithmetic.
 actual=np.array(actual,dtype='i')
 kv=padded(m,pre)
 for i in range(32):
  inp=x[16:17,lane] if i==0 else actual[i-1:i]
  law,kv=fn(mx.concatenate([mx.array(inp),blank]),offset(16+i),kv)
  b=np.asarray(law)[0];a=np.asarray(cuts[i])[0]
  counters[1]+=int((a!=b).sum())
  TV.extend((np.abs(np.diff(a,axis=-1,prepend=0)-np.diff(b,axis=-1,prepend=0)).sum(-1)/(2*TICKET)).tolist())
 print(lane,counters[0],counters[1],np.mean(TV),np.max(TV),digest(actual),flush=True)
def main():
 mx.set_cache_limit(140*1024**2);m=Model();fn=kernel(m);x=inputs()
 print('lane all_columns width1_vs2_cdf_diff tv_mean tv_max hash')
 for lane in [22,24]:verify(lane,fn,m,x)
if __name__=='__main__':main()
