"""Mask-only replay, charging one matrix read per body dispatch and tile union per head."""
from pathlib import Path
from collections import defaultdict
from math import ceil
import csv,gzip,sys,random
import numpy as np
constants={'smol':(49152,576,135e6),'qwen':(151936,896,494e6)}
def read(name,tile=32):
 v,d,n=constants[name]
 head=v*d/(n-v*d)
 raw=np.frombuffer(gzip.open(f'work/{name}.masks.gz','rb').read(),np.uint8).reshape(-1,v//8)
 masks=[]
 for r in raw:
  bits=np.unpackbits(r,bitorder='little')
  count=bits.sum()
  assert count>0
  m=bits.reshape(-1,tile).any(axis=-1)
  key=int.from_bytes(np.packbits(m,bitorder='little'),'little')
  # Exactly one legal token needs no output logits.
  masks.append((0 if count==1 else key, int(count),int(m.sum())))
 seq=defaultdict(list)
 for r in csv.DictReader(open(name+'.csv')):
  if r['status']=='ok':
   ids=list(map(int,r['mask_ids'].split()))
   seq[r['group']].append([masks[i]for i in ids])
 return seq,v//tile,head
class Request:
 def __init__(self,uid,seq,t):
  self.seq=seq;self.uid=uid;self.idx=0;self.wait=t;self.start=t
 @property
 def x(self):return self.seq[self.idx]
def merge(rows):
 mask=0
 for r in rows:mask|=r.x[0]
 return mask.bit_count()
def run(seqs,V,T,B,N,policy,hold=1,guard=3,threshold=.4,cf=1):
 # Work-conserving body dispatch. Only visible mask, age and request ID determine priority.
 t=0;streams=iter(enumerate(seqs));pool=[];pending=[];exhausted=False
 C=B*cf
 full=cost=trace=padded=0
 arr=[];gaps=[];flow=[];wait=[];visible=0
 def refill():
  nonlocal exhausted
  while len(pool)+len(pending)<N:
   try:i,z=next(streams)
   except StopIteration:exhausted=True;break
   pool.append(Request(i,z,t))
 refill()
 dense=lambda r:r.x[2]>=V*threshold
 deadline=guard*ceil(N/B)
 while pool or pending:
  assert pool
  m=min(B,len(pool))
  oldest=pool[0];imp=any(t-r.wait>=deadline for r in pool)
  d=[r for r in pool if dense(r)]
  s=[r for r in pool if not dense(r)]
  if policy in ('age','hold')or imp:chosen=pool[:m]
  elif policy=='match':
   chosen=(d+s if dense(oldest)else s+d)[:m]
  elif policy in ('sort','fused'):
   if len(s)>=m and (not pending and (len(d)<m or not dense(oldest))):chosen=s[:m]
   else:chosen=(d+s)[:m]
  else:raise ValueError(policy)
  take=set(chosen);pool=[r for r in pool if r not in take]
  paid=[];slow=[r for r in chosen if dense(r)]
  fast=[r for r in chosen if not dense(r)]
  # At most hold additional rounds of output deferral. A discrete token is
  # released only with its own projection or an exactly singleton mask.
  pending.extend((r,t) for r in slow)
  if pending and (policy not in ('hold','fused')or t-pending[0][1]>=hold or
       len(pending)>N-B or len(pending)>=C or exhausted):
   paid=[r for r,_ in pending];wait.extend(t-q for _,q in pending);pending=[]
  paid+=fast
  tiles=sum(merge(paid[i:i+C])for i in range(0,len(paid),C))
  if not exhausted:
   trace+=len(paid)
   padded+=m
   cost+=tiles
   full+=1
  t+=1
  for r in sorted(paid,key=lambda r:(r.wait,r.uid)):
   r.idx+=1;gaps.append(t-r.wait)
   if r.idx<len(r.seq):r.wait=t;pool.append(r)
   else:flow.append((t-r.start)/r.idx)
  refill()
 return [trace,full,padded,full*B/max(1,trace),cost/max(1,full)/V,(full+T*cost/V)*B/max(1,trace),np.mean(gaps),np.quantile(gaps,.99),max(gaps),np.mean(flow),np.quantile(flow,.95),np.mean(wait)if wait else 0]
def main():
 out=csv.writer(sys.stdout)
 out.writerow('model,scope,B,N,policy,seed,emitted,waves,issued,body,tiles,weight,gap,p99_gap,max_gap,mean_flow,p95_flow,lag'.split(','))
 for model in sys.argv[1:]:
  dataset,V,T=read(model)
  allseq=sum(dataset.values(),[])
  for scope,group in [('all',allseq)]:
   for seed in [5147]:
    z=group.copy();random.Random(seed).shuffle(z)
    for B in (4,8,16):
     for N in (B,B+B//4,B+B//2,2*B):
      for policy in ('age','match','sort','hold','fused'):
       out.writerow([model,scope,B,N,policy,seed,*run(z,V,T,B,N,policy)]);sys.stdout.flush()
if __name__=='__main__':main()
