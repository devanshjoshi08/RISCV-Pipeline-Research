"""Postselected four-Web-PC list controls using fixed-width PIP schedules.
Any branch pointer is accessible no earlier than its execution cycle + 2.
Head mappings update after the observed terminal and all nodes are ready.
Not a prediction of whether the branch is a pointer-termination test.
"""
import gzip,heapq,csv
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parent
def read(case):
 rows=[]
 for line in gzip.open(ROOT.parent/f'audit/anchor_web/pip.{case}.policy2.lag2.gz','rt'):
    row=list(map(int,line.split()))
    assert len(row)==45
    rows.append(row)
 rows.sort(key=lambda r:r[1])
 return rows
def evaluate(case):
 rows=read(case)
 chosen=set()
 with gzip.open(ROOT/'timed-pip-ab-400000-2.csv.gz','rt') as f:
   for r in csv.DictReader(f):
     if r['name']==case+'.2' and r['model']=='changing':chosen.add(int(r['n'])+1)
 running=defaultdict(list)
 pending=[]; serial=0
 models=['previous','head','head_any','first_node','node','node_any']
 lengths={m:{} for m in models};chooser=Counter();table=defaultdict(Counter)
 baseline=Counter()
 for r in rows:
   pc,n,f,x,b,t,val=r[0],r[1],r[3],r[4],r[7],r[10],r[37]
   assert x>f
   cont=int((pc&0xffff)==0x79e8)
   assert (t==cont)==bool(val),(r,cont)
   while pending and pending[0][0]<=f:
     ready,_,op,args=heapq.heappop(pending)
     if op=='close':
       src,chain=args
       q=len(chain)
       lengths['previous'][src]=q
       lengths['head'][src,chain[0]]=q
       lengths['head_any'][chain[0]]=q
       for k,p in enumerate(chain):
         lengths['first_node'][src,p]=q-k
         lengths['node'][src,p]=q-k
         lengths['node_any'][p]=q-k
     elif op=='train':
       key,good=args
       chooser[key]=max(-8,min(15,chooser[key]+(1 if good else -1)))
   a=running[pc];rank=len(a);votes={}
   if rank:
     votes['previous']=lengths['previous'].get(pc)
     head,deadline=a[0]
     if deadline<=f and (pc,head) in lengths['head']:
       votes['head']=lengths['head'][pc,head]
     if deadline<=f and head in lengths['head_any']:votes['head_any']=lengths['head_any'][head]
     if deadline<=f and (pc,head) in lengths['first_node']:votes['first_node']=lengths['first_node'][pc,head]
     for k in range(rank-1,-1,-1):
        ptr,deadline=a[k]
        if deadline>f:continue
        if (pc,ptr) in lengths['node']:votes['node']=lengths['node'][pc,ptr]+k
        if ptr in lengths['node_any']:votes['node_any']=lengths['node_any'][ptr]+k
        break
   if n>400000:
      baseline[pc,'total']+=1;baseline[pc,'miss']+=b!=t
   for m,q in votes.items():
      if q is None or q<rank:continue
      pred=(q==rank)^cont
      key=pc,m,pred
      if pred==b:continue
      good=pred==t
      if n>400000:
        c=table[pc,m];c['raw']+=1 if good else -1
        if chooser[key]>=3:
          c['wins']+=good;c['losses']+=not good
          if n in chosen:c['overlap']+=1 if good else -1
      serial+=1;heapq.heappush(pending,(x+2,serial,'train',(key,good)))
   if t==cont:a.append((val,x+2))
   elif rank:
      serial+=1
      heapq.heappush(pending,(max(x+2,max(d for _,d in a)),serial,'close',(pc,[p for p,_ in a])))
      running[pc]=[]
 for pc in sorted(running):
   for m in models:
      c=table[pc,m]
      yield [case,hex(pc),m,baseline[pc,'total'],baseline[pc,'miss'],*[c[k] for k in ['raw','wins','losses','overlap']]]
if __name__=='__main__':
 with (ROOT/'web-head.csv').open('w') as fo:
   w=csv.writer(fo,lineterminator='\n');w.writerow('case pc model total base raw wins losses overlap'.split())
   for case in ['web_0_0','web_0_1']:w.writerows(evaluate(case))
