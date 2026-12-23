"""Projection-only and reduced-tree shape screen using archived target paths."""
import csv,heapq,itertools,collections
from pathlib import Path
def ceil(n,b):return (n+b-1)//b*b
def choose(roots,width,n,cap,live=None):
 heap=[(0,z)for z in roots];heapq.heapify(heap)
 seen=set()
 while heap and len(seen)<cap:
  cost,z=heapq.heappop(heap);seen.add(z)
  for j in range(width):
   u=z%n*width+j+1;k=z-z%n+u
   if u<n and (live is None or k in live):heapq.heappush(heap,(cost+1+16*j,k))
 return seen
def replay(paths,width,n,cap,live=None):
 later=list(map(list,paths));passes=[]
 while any(later):
  keep=choose([v[0]for v in later if v],width,n,cap,live)
  assert keep
  passes.append(len(keep))
  for v in later:
   while v and v[0]in keep:v.pop(0)
 return passes
def cases(model,exit,width):
 tag=f'{model}_{exit}_{width}';n=63 if width==2 else 85
 raw=list(csv.reader(open(f'cache/{tag}.mask')))
 paths=collections.defaultdict(list)
 for r in csv.DictReader(open(f'../../audit/reject_{tag}_paths.csv')):
  paths[int(r['request']),int(r['draw'])].append(int(r['node']))
 masks={}
 for sid,draw,scope,guard,a,b in raw:
  if scope=='0' or guard=='0':continue
  key=int(sid),int(draw)
  u,v=[{i for i in range(n)if m[i]=='1'} for m in (a,b)]
  assert set(paths[key])<=v<=u
  masks[key+(int(scope),)]=(u,v)
 for b in (1,4,8):
  for s in range(0,16,b):
   reqs=[(t%8)*2+t//8 for t in range(s,s+b)]
   for draw in range(16):
    p=[[i+j*n for i in paths[t,draw]]for j,t in enumerate(reqs)]
    wanted=sum(map(len,p))
    for scope in (1,2):
     a,c=[set(i+j*n for j,t in enumerate(reqs) for i in masks[t,draw,scope][k]) for k in (0,1)]
     def row(policy,cap,emitted,seen,phys,passes,queries):
      return [model,exit,width,scope,b,s,draw,policy,cap,wanted,emitted,seen,phys,passes,queries]
     for name,mask in [('all',range(n*b)),('cond',a),('joint',c),('ideal',range(wanted))]:
      yield row(name,0,wanted,n*b,len(mask),1,[len(mask)])
     for cap in [16,32,64,128]:
      if cap>max(64,ceil(n*b,16)):continue
      keep=choose([j*n for j in range(b)],width,n,cap)
      reached=sum(i in keep for path in p for i in path)
      for name,mask in [('cut',keep),('cutcond',keep&a),('cutjoint',keep&c)]:
       yield row(name,cap,reached,len(keep),len(mask),1,[len(mask)])
      for name,mask in [('blind',None),('rcond',a),('rjoint',c)]:
       waves=replay(p,width,n,cap,mask)
       yield row(name,cap,wanted,n*b,sum(waves),len(waves),waves)
def sweep():
 g=collections.defaultdict(lambda:[0]*11)
 for model in ('smol','qwen'):
  for exit in ('early','late'):
   for width in (2,4):
    for m,e,w,s,b,r,d,mode,cap,wanted,used,body,head,passes,waves in cases(model,exit,width):
     z=g[m,e,w,s,b,mode,cap]
     v=[1,wanted,used,body,head,passes,*[sum(ceil(j,tile)for j in waves)for tile in (16,32,64)],ceil(body,16),ceil(body,32)]
     for j,q in enumerate(v):z[j]+=q
 with open('packed.csv','w')as f:
  writer=csv.writer(f);writer.writerow('model exit width scope batch mode cap n needed emitted body head passes tile16 tile32 tile64 body16 body32'.split())
  for key,vals in sorted(g.items()):writer.writerow([*key,*vals])
if __name__=='__main__':sweep()
