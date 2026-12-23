"""Flat product coupling on both real-model GPU implementations."""
from pathlib import Path
import sys,random
from direct import Star
from ranktest import Large
import numpy as np
import mlx.core as mx
import csv
class Flat:
 def __init__(self,h):
  assert h in (8,9)
  self.h=h
  if h==8:
   import integer_loop as m
   import integer as ri
   code=Path('integer.metal').read_text()
   src=ri.prelude
   self.step=ri.step
   self.out=80
  else:
   import nine_loop as m
   import port9 as ri
   code=ri.resolve_source()
   src=ri.prelude
   self.step=ri.step;self.out=88
  self.m=m;self.v=m.V
  self.original=m.advance
  src=src[:src.index('struct RankNode')]+src[src.index('inline int leaf_transfer'):src.index('inline uint rank_transport')]
  src+=f'\n#define HNUM {h}\n#define VOCAB {m.V}\n'+Path('direct.inc').read_text()
  code=code.replace('threadgroup uint prefix', 'threadgroup int hit[HNUM];threadgroup uint hold[HNUM];\nthreadgroup uint prefix')
  code=code.replace('    heads[','    hit[h]=y;hold[h]=r;\n    heads[')
  code=code.replace('if(!local&&!joint){','threadgroup_barrier(mem_flags::mem_threadgroup);\nif(!local&&!joint){')
  code=code.replace('Wide out;', 'Wide out=small(0);')
  code=code.replace('rank_transport(p,q,prefix,prior,salt,ids,inrank,out)','direct_transport(p,q,prefix,prior,salt,ids,inrank,hit,hold)')
  self.rank=mx.fast.metal_kernel(name='flat'+str(h),input_names=['state','previous','target','tape'],output_names=['heads','ranks','coupled','status'],source=code,header=src)
  self.test=False
  self.freq=[0]*20
 def oracle(self,q,p,x,r,salt):
  star=Star.__new__(Star)
  star.width=self.h
  star.leaf=[Large(a,b,s)for a,b,s in zip(q,p,salt)]
  x=tuple(x)
  u=star.pack(x,r,0)
  y,v,hops=star.forward(x,u)
  eager,_=star.independent(x,r)
  if eager==x:code=1
  elif star.size(x)[1]==0 and star.size(eager)[0]==0:code=2
  elif not hops:code=3
  else:code=hops+3
  self.freq[code]+=1
  return list(y),0,code,v
 def advance(self,state,previous,target,tape,mode):
  if mode!=3:return self.original(state,previous,target,tape,mode)
  h=self.h
  heads,ranks,chosen,status=self.rank(inputs=[state,previous,target,tape],template=[('joint',1)],grid=(h*128,1,1),threadgroup=(h*32,1,1),output_shapes=[(4,h)]*4,output_dtypes=[mx.int32,mx.int32,mx.int32,mx.uint32])
  inp,nxt=self.step(inputs=[state,target,chosen,heads,ranks,status,tape],template=[('retain',1)],grid=(4*h,1,1),threadgroup=(4*h,1,1),output_shapes=[(4,h),(self.out+32*h,)],output_dtypes=[mx.int32,mx.int32])
  return inp,nxt,heads,ranks,chosen,status
 def check(self,n):
  h=self.h;v=self.v
  rng=np.random.default_rng(81242)
  for rep in range(n):
   def law():
    w=rng.random((4,h,v))
    w[...,24:]=0
    w[...,:24][rng.random((4,h,24))<.17]=0
    if rep%5==0:w[...,1:]=0;w[...,0]=1
    c=(w**4).cumsum(-1)
    return np.rint(c/c[...,-1:]*(1<<24)).astype('i')
   p,q=law(),law()
   if rep%3:
    frac=.52 if rep%3==1 else .83
    a,b=q,p
    q=np.rint(frac*a+(1-frac)*b).astype('i')
    p=np.rint(frac*b+(1-frac)*a).astype('i')
   deck=rng.integers(1<<32,size=(8,4,32),dtype='u4')
   t=rng.integers(1<<24,size=(4,h),dtype='i')
   a=np.zeros(self.out+h*32,np.int32);a[3]=8
   x=a[16:16+4*h].reshape(4,h);x[:]=np.sum(q<=t[...,None],axis=-1)
   r=a[16+4*h:self.out].reshape(4,h)
   for i in range(4):r[i]=t[i]-np.where(x[i]==0,0,q[i,np.arange(h),x[i]-1])
   result=self.advance(*map(mx.array,(a,q,p,deck)),3)
   mx.eval(result)
   inp,b,heads,ranks,ys,stats=map(np.asarray,result)
   assert b[11]==0
   for j in range(4):
    y,_,code,_=self.oracle(np.diff(q[j,:,:24],axis=-1,prepend=0).tolist(),np.diff(p[j,:,:24],axis=-1,prepend=0).tolist(),x[j].tolist(),r[j].tolist(),(deck[0,j,:h]>>8).tolist())
    assert np.array_equal(ys[j],y) and code==stats[j,7],(rep,j,y,ys[j],code,stats[j,7])
  print(h,4*n,*self.freq[1:14],sep=',')
if __name__=='__main__':
 print('h,n,identity,eager,common,one,two,three,four,five,six,seven,eight,nine,ten')
 for h in [8,9]:Flat(h).check(500)
