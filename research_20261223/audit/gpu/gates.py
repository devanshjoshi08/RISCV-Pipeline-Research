"""Compare active GPU transitions with a rational implementation and measure its finite gates."""
from fractions import Fraction as Frac
from collections import defaultdict
from bench import *
import numeric as tracer
M=1<<23
src=Path('resolve.metal').read_text()
def replace(before,after):
 global src
 assert src.count(before)==1,before
 src=src.replace(before,after)
head=Path('core.metal').read_text()+r"""
inline int countbelow(float a,float b){
 int lo=0,hi=8388608;
 while(lo<hi){
  int mid=(lo+hi)/2;
  if(coin(uint(mid)<<9)*b<a)lo=mid+1;
  else hi=mid;
 }
 return lo;
}
"""
replace('heads[row*8+h]=keep?', 'rates[row*32+h]=countbelow(float(a),float(b));heads[row*8+h]=keep?')
replace('if(ell[k]>=0)continue;', 'rates[row*32+8+k*2]=-1;rates[row*32+9+k*2]=-1;if(ell[k]>=0)continue;')
replace('if(z<one){','rates[row*32+8+k*2]=countbelow(one,1.0f-pu*pv);rates[row*32+9+k*2]=countbelow(one+two,1.0f-pu*pv);if(z<one){')
replace('uint changed=coin','rates[row*32+24]=countbelow(metal::exp(metal::min(0.0f,ell[1])),1.0f);uint changed=coin')
measure=mx.fast.metal_kernel(name='audit_resolve',input_names='state previous target tape axis'.split(),output_names=['heads','tree','rates'],header=head,source=src,compile_options={'math_mode':'safe'})
delta=defaultdict(list);counts=defaultdict(int)
def coin(u):return Frac(2*(int(u)>>9)+1,2*M)
def diff(kind,fp,exact):
 if fp<0:counts['inactiveFP']+=1;return
 delta[kind].append(float(abs(Frac(int(fp),M)-exact)))
def inspect(st,prev,target,rng,actual_heads,actual_tree):
 s=st.copy();s[2]=0
 a,b,c=measure(inputs=[mx.array(s),mx.array(prev),mx.array(target),mx.array(rng),axis],template=[('stride',64),('method',1)],grid=(1024,1,1),threadgroup=(256,1,1),output_shapes=[(4,H),(4,H),(4,32)],output_dtypes=[mx.int32]*3)
 mx.eval(a,b,c)
 assert np.array_equal(np.asarray(a),actual_heads) and np.array_equal(np.asarray(b),actual_tree)
 gates=np.asarray(c)
 for row in range(min(4,st[3]-st[0])):
  counts['row']+=1
  q=np.diff(prev[min(3,row+int(st[1]))],axis=-1,prepend=0)
  p=np.diff(target[row],axis=-1,prepend=0)
  t=rng[row];x=st[16+8*row:24+8*row];u=gates[row];y=list(x)
  pr={};rev={};mask={}
  for h in range(H):
   i=h+8;a=int(p[h,x[h]]);b=int(q[h,x[h]])
   assert b>0
   pr[i]=Frac(a,b);mask[i]=0;rev[i]=Frac(1)
   if a<b:
    pos=np.maximum(p[h]-q[h],0).cumsum()
    rank=((int(t[h])<<32|int(t[h+8]))*int(pos[-1]))>>64
    j=int(np.searchsorted(pos,rank,side='right'));assert p[h,j]>q[h,j]
    y[h]=j;mask[i]=1<<h;rev[i]=Frac(int(q[h,j]),int(p[h,j]))
   threshold=min(1,pr[i]);diff('heads',u[h],threshold)
   expected=x[h] if coin(t[16+h])<threshold else y[h]
   counts['head_diffs']+=int(actual_heads[row,h]!=expected)
  for i in reversed(range(1,8)):
   l,r=i*2,i*2+1;L,R=pr[l],pr[r]
   pr[i]=L*R
   if pr[i]>=1:mask[i]=0;rev[i]=Frac(1)
   elif L>=1:mask[i]=mask[r];rev[i]=rev[r]/L
   elif R>=1:mask[i]=mask[l];rev[i]=rev[l]/R
   else:
    cl=(1-L)*max(R-rev[l],0)/(1-rev[l])/(1-L*R)
    cr=(1-R)*max(L-rev[r],0)/(1-rev[r])/(1-L*R)
    diff('left',u[8+2*i],cl);diff('either',u[9+2*i],cl+cr)
    sample=coin(t[24+i])
    if sample<cl:mask[i]=mask[l];rev[i]=rev[l]/R
    elif sample<cl+cr:mask[i]=mask[r];rev[i]=rev[r]/L
    else:mask[i]=mask[l]|mask[r];rev[i]=rev[l]*rev[r]
   assert pr[i]>=1 or rev[i]<1
  keep=min(1,pr[1]);diff('root',u[24],keep)
  edit=0 if coin(t[32])<keep else mask[1]
  expected=[y[h] if (edit>>h)&1 else x[h] for h in range(H)]
  counts['tree_diffs']+=int(not np.array_equal(expected,actual_tree[row]))
def main():
 tracer.inspect=inspect
 mx.set_cache_limit(140*1024**2)
 model=Model();fn=kernel(model);x=inputs()
 for lane in [22,24,27,30]:tracer.verify(lane,fn,model,x)
 print('totals',dict(counts))
 for k,e in delta.items():print(k,'n',len(e),'positive',sum(x!=0 for x in e),'mean',np.mean(e),'max',max(e))
if __name__=='__main__':main()
