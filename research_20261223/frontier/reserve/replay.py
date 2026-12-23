import csv,math,numpy as np
from pathlib import Path
s=Path('chainrank.py').read_text();a=s.index(' def extras(');b=s.index(' def labels(')
import textwrap
exec(textwrap.dedent(s[a:b]))
def proposal(ctx):
 n=len(ctx)
 for m in range(min(n-1,16),-1,-1):
  r={}
  for j in range(m,n):
   if ctx[n-m:]==ctx[j-m:j]:
    x=ctx[j];r[x]=(r.get(x,(0,0))[0]+1,j)
  if r:
   x=max(r,key=r.get);k,j=r[x];count=sum(v[0]for v in r.values())
   h=-sum(v[0]/count*math.log(v[0]/count)for v in r.values())
   return x,m,count,k,n-j,k/count,h
 raise ValueError()
def features(c,x):
 token,m,n,h,g,q,e=proposal(x)
 f=[q,q*q,math.log(q),e,e*e,len(x)/192,math.log(g),math.log1p(m),math.log(n),math.log(h),
    c=='cpp',c=='json',*[m>z for z in (0,1,3,7,14)]]
 return token,f
def main(name):
 prompts={}
 for line in open(name+'.txt'):
  tag,idx,n,*ids=line.split()
  prompts[tag,int(idx)]=list(map(int,ids[:96]))
 R=list(csv.DictReader(open(name+'_generate.csv')))
 assert len(R)==96*64
 D=4;Y=np.zeros((96,64),int);U=np.zeros_like(Y,dtype=float);A=np.zeros_like(U);P=[]
 tags=list(prompts);ref={k:i for i,k in enumerate(tags)};rgen=np.random.default_rng(97537)
 for r in R:
  key=r['domain'],int(r['id']);i=ref[key];pos=int(r['len'])-96
  ctx=prompts[key];assert len(ctx)==pos+96
  x,_=features(key[0],ctx)
  y=Y[i,pos]=int(r['accepted']);a=A[i,pos]=float(r['a']);u=U[i,pos]=float(r['u'])
  assert x==int(r['token'])and bool(y)==(u<a)and (x==int(r['out']))==bool(y)
  ctx.append(int(r['out']))
 # Couple each policy to the same realized next-token trajectory. Own Gumbel's
 # exponential coordinate conditioned on the winner uses memorylessness.
 E=A*rgen.exponential(size=A.shape)+(1-Y)*rgen.exponential(size=A.shape)
 G=1-np.exp(-E)
 for (tag,idx),ctx in prompts.items():
  for t in range(64):
   path=ctx[:96+t]
   for i in range(D):
    x,a=features(tag,path)
    P.append(a);path.append(x)
 F=np.asarray(P,float).reshape(96,64,D,-1)
 q=F[:,:,:,0]
 raw=np.minimum(q*.9,.95)
 scores={'raw':raw,'fixed':np.full_like(q,.75),'noise':np.zeros_like(q),'blind':np.zeros_like(q),'both':np.zeros_like(q),'gumbel':np.zeros_like(q),'oracle':np.zeros_like(q)}
 def ahead(z):
   return np.lib.stride_tricks.sliding_window_view(np.pad(z,((0,0),(0,D-1))),D,axis=1)
 future=ahead(U);gbase=ahead(G)
 scores['noise']=1-future;scores['oracle']=ahead(Y)
 for fold in (0,1):
  tr=np.arange(96)%2==fold
  av=A[tr].flatten();ns=len(av)
  X=F[tr,:,0,:].reshape(ns,-1)
  W=F[~tr].reshape(ns*D,-1)
  interp=fit(X,av,np.ones(ns,dtype=bool))
  scores['blind'][~tr]=interp(W).reshape(-1,64,D)
  u=np.tile((np.arange(16)+.5)/16,(ns,1));f=extras(X,u)
  y=(av[:,None]>u).astype(float);g=np.exp(np.log(1-u)*(1-av[:,None])/np.maximum(1e-70,av[:,None]))
  for tag,target,coord in [('both',y,future),('gumbel',g,gbase)]:
   clf=fit(f,target.ravel(),np.ones(len(f),bool))
   scores[tag][~tr]=clf(extras(W,np.clip(coord[~tr],1e-13,1-1e-13).reshape(-1,1))).reshape(-1,64,D)
 # Stable order. Earlier depths at each request always precede later depths.
 for k in scores:scores[k]=np.cumprod(scores[k],axis=2)
 for dom,tag in enumerate(('cpp','json','text')):
  for fold in (0,1):
   index=32*dom+np.arange(fold,32,2)
   for K in (4,8,16,24):
    for rep in range(12):
     ids=rgen.permutation(index).reshape(2,8)
     for key,v in scores.items():
      pos=np.zeros_like(ids)
      for it in range(12):
       rank=v[ids,pos].reshape(2,-1)
       if key=='fixed':
        rank=np.broadcast_to(-np.arange(D), (2,8,D)).reshape(2,-1)
       order=np.argsort(-rank,axis=-1,kind='stable')[:,:K]
       alloc=np.zeros_like(rank,dtype=bool)
       np.put_along_axis(alloc,order,True,axis=1);alloc=alloc.reshape(2,8,D)
       assert not np.any(alloc[:,:,1:]&~alloc[:,:,:-1])
       ok=scores['oracle'][ids,pos]
       pos+=1+(ok*alloc).sum(axis=2)
       if it in (0,5,11):
        yield name,tag,fold,K,rep,key,it+1,int(pos.sum()),int(pos.min()),int(pos.max())
with open('throughput.csv','w')as f:
 w=csv.writer(f);w.writerow('model,domain,fold,k,rep,mode,waves,tokens,minimum,maximum'.split(','))
 for n in ('smol','qwen'):w.writerows(main(n));f.flush()
