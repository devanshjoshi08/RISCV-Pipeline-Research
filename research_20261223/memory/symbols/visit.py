"""Program-order projection of a hot traversal. No implicit access to current ranks."""
from heap_score import rows,here
from collections import OrderedDict,Counter
import csv,bisect,sys
from statistics import median
edges={'f098':1,'f2b0':1,'f294':0,'f4b4':1,'f100':0,'f1f8':0,'f16c':-1}
rank={'f170','f1c8','f48c'}
slots={'f158','f1a4','f23c'}
events=[]
base=None
starts=[]
for n,p,ea,v,kind,w,idx in csv.reader((here/'.build/carry.csv').open()):
 if n=='n':continue
 if not (p in edges or p in rank or p in slots or p in ('f134','f284','f174')):continue
 n=int(n);ea=int(ea);v=int(v);idx=int(idx)
 if p=='f174':base=v
 if p=='f134':
   starts.append((n,v))
 elif p in edges and idx==edges[p]:
   events.append((n,'E',ea-24,v,p))
 elif p in rank:events.append((n,'R',ea-40,v,p))
 elif p=='f284' and v:
   if base is not None:assert ea==base+idx*8
   events.append((n,'I',v,idx,p))
 elif p in slots:events.append((n,'S',ea,bool(v),p))
episodes=[]
start=0
for r in rows:
 while start<len(starts) and starts[start][0]<r['n']:
  episodes.append([starts[start],[]]);start+=1
 if episodes:episodes[-1][1].append(r)
class Table(OrderedDict):
 def __init__(self,n):
  super().__init__();self.cap=n
 def add(self,k,v):
  self[k]=v;self.move_to_end(k)
  if len(self)>self.cap:self.popitem(last=False)
def run(cap,kind,lag,mode,delay=12,edgecap=64,detail=None):
 e=Table(edgecap);d=Table(cap);s=Table(32);i=0
 def update(until):
  nonlocal i
  while i<len(events)and events[i][0]<=until:
   t,q,k,v,p=events[i]
   if q=='E':e.add(k,(v,p))
   elif q=='S':s.add(k,v)
   elif q in kind:d.add(k,v)
   i+=1
 cnt=Counter()
 for (t,seed),steps in episodes:
  update(t)
  known=[];cur=seed;seen=set()
  for j in range(48):
   if cur not in e:break
   cur,pc=e[cur]
   if cur in seen:break
   seen.add(cur)
   known.append((cur,d.get(cur),pc))
   if cur==seed:break
  active=0;pending=[]
  for j,r in enumerate(steps):
   n=r['n'];eval=n>400000
   update(n-lag)
   actual=r['rank']
   projected=(j<len(known) and t+lag+delay*(j+2)<=n)
   node,key,pc=known[j]if projected else (None,None,None)
   good=node==r['node']
   if mode=='oracle_node':key=d.get(r['node'])
   if mode=='oracle_rank':key=actual
   available=key is not None and 0<=key<64
   valid=available
   real=active>>actual&1
   if eval:
      cnt['n']+=1;cnt['miss']+=r['wrong'];cnt['proj']+=projected;cnt['node']+=good
      cnt['rank']+=available and key==actual;cnt['known']+=available
      cnt['rec_bad']+=real==r['taken']
   if available:
      if mode in ('stale','oracle_node','oracle_rank','quiet','quiet8','occupied','clear','earliest','tree','recent'):
         addr=r['base']+8*key
         valid=addr in s;occupied=s.get(addr)
         prev_gap=n-steps[j-1]['n'] if j else 100000
         if mode=='quiet':valid&=prev_gap>lag
         if mode=='quiet8':valid&=prev_gap>lag+8
         if mode=='occupied':valid&=bool(occupied)
         if mode=='clear':valid&=not occupied
         if mode=='earliest':valid&=prev_gap>lag or all(x is not None and x!=key for a,x,u in pending if n-u<=lag)
         if mode=='tree':
           valid&=bool(occupied) and all(x is not None and x>key for a,x,u in pending if n-u<=lag)
         if mode=='recent':
           pending_ids=[x for a,x,u in pending if n-u<=lag]
           valid&=None not in pending_ids
           if key in pending_ids:occupied=True
      elif mode=='mask':occupied=(active>>key)&1
      elif mode=='carry':
         st=sum(1<<a for a,k,x in pending if x+lag<=n)
         st+=sum(1<<k for a,k,x in pending if x+lag>n and k is not None)
         occupied=(st>>key)&1
      elif mode=='conservative':
         st=sum(1<<a for a,k,x in pending if x+lag<=n)
         for a,k,x in pending:
           if x+lag>n:
             if k is not None:st+=1<<k
             else:valid=False
         occupied=(st>>key)&1
      else:raise ValueError(mode)
   if eval and valid:
     correct=bool(occupied)!=bool(r['taken'])
     cnt['emit']+=1
     cnt['fix']+=r['wrong']and correct;cnt['break']+=not r['wrong']and not correct
     if detail:detail.write(f"{n},{j},{key},{actual},{int(good)},{int(not occupied)},{int(r['taken'])},{int(r['wrong'])},{pc}\n")
   active+=1<<actual
   pending.append((actual,key if available else None,n))
 cnt['saved']=cnt['fix']-cnt['break']
 return cnt
if __name__=='__main__':
 fields='n miss proj node known rank rec_bad emit fix break saved'.split()
 print('cap,kind,lag,mode,'+','.join(fields))
 for cap,kind in [(64,'R'),(64,'I'),(64,'RI'),(256,'RI'),(65536,'RI')]:
  for lag in [64,128]:
   for mode in ('stale','oracle_node','oracle_rank','mask','carry','conservative'):
    rr=run(cap,kind,lag,mode)
    print(cap,kind,lag,mode,*(rr[k]for k in fields),sep=',',flush=True)
