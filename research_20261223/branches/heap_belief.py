"""Counterfactual, branch-only PC-specific controls. Nothing in inputs
depends on the current or previously observed *data* rank. Priors designed
after the exploratory int_1_0 profile. No automatic PC discovery claimed.
"""
import csv,sys,math
from collections import Counter,defaultdict,deque
from functools import lru_cache
import heap_trace as replay
@lru_cache(None)
def prior(phase,d):
    # Rank weights. Less reliable insertions bias toward small ranks.
    exact=[(i,(1<<max(0,9-i))) for i in range(17)]
    if phase=='root':return ((d,1),)
    if phase=='new':return tuple(exact)
    if phase=='first':return tuple((i,v+(2048 if i==0 else 0))for i,v in exact)
    if phase=='tail':return tuple((i,v+(4096 if i==1 else 0))for i,v in exact)
    return tuple((i,4096 if i==d else 170 if i+1==d else 8 if i<d else 3)for i,_ in exact)
def distribution(w,phase,d):
    # P(empty) given guessed rank distribution before current decision.
    yes=allwt=0
    for mask,p in w.items():
       for r,q in prior(phase,d):
          if not(mask>>r&1):yes+=p*q
          allwt+=p*q
    return yes/allwt if allwt else .5
def filter_state(w,phase,d,carry,cap):
    nxt=defaultdict(float)
    for mask,p in w.items():
       for r,q in prior(phase,d):
          state=mask>>r
          # Each carry observes exactly one occupied slot from the rank up.
          if (state&((1<<(carry+1))-1))==(1<<carry)-1:
             nxt[mask+(1<<r)]+=p*q
    if not nxt:return {}
    top=sorted(nxt.items(),key=lambda x:-x[1])[:cap]
    return {k:v/top[0][1]for k,v in top}
def stage(r):
    j,c,k=r['j'],r['c'],r['k']
    if j<c-1:return 'child'
    if j<c:return 'first'
    if j<c+k:return 'new'
    if r['key']>=0:return 'root'
    return 'tail'
class Perceptron:
  def __init__(self,N):
      self.q=deque();self.W=[0]*N;self.N=N
  def step(self,t,features,after):
      w=self.W
      while self.q and self.q[0][0]+64<=t:
          n,idx,label=self.q.popleft()
          for k in idx:w[k]=max(-63,min(63,w[k]+label))
      ids=[(((i+1)*0x1d872b41^(x*0x9e3779b9))&0xffffffff)>>(32-int(math.log2(self.N)))for i,x in enumerate(features)]
      value=sum(w[k]for k in ids)
      answer=int(value>=0)
      # In simulator phase this would enqueue once label arrives if the
      # saved margin was weak or wrong. No fast path until t+64.
      label=1 if after else -1
      if value*label<=32:self.q.append((t,ids,label))
      return answer
def test(rows,cap,labels):
   counts=defaultdict(Counter);ps=[Perceptron(8192)for _ in range(5)]
   prev_epoch=-1
   for r in rows:
      n=r['n'];y=r['taken'];ng=r['pred'];covered=r['key']>=0
      if not r['safe'] or r['guess']<0:continue
      phase=stage(r);d=r['guess'];j=r['j'];c=r['c'];k=r['k'];s=r['r'];b=r['prevcarry']
      if r['epoch']!=prev_epoch:
         assert j==0
         w={0:1.};prev=None;hyp=bits=walk=0;prev_epoch=r['epoch']
      if prev is not None:
         assert j==priorj+1
         w=filter_state(w,*prev,b,cap)
         bits+=1-b
         walk=(walk<<3|int(b))&0xffff
      priorj=j
      q=distribution(w,phase,d);prev=phase,d
      pred={};obs=[0,ng,r['tage'],r['tsc'],r['conf'],4*r['conf']+ng,int(r['hit'])//4,j,c,k,s,j-c,j-c-k,j-c-k-s,j//4,c//4]
      carry=obs+[b,bits,j-bits,bits-c,walk&63,walk&511,walk&4095,walk]
      order=carry+[d,d-c,d-bits,d-k,r['key'],d-j,int(d<=c),int(d<=bits),int(d==0),int(d==1),min(7,d)]
      t=(hyp>>d)&1
      roll=order+[t,hyp&31,(hyp>>max(0,d-2))&31,(hyp>>d)&7,(hyp>>d)&31,hyp.bit_count(),hyp.bit_count()-bits]
      prob=roll+[int(q*16),int(q*4),int(q>.5),int(bool(w))]
      hyp+=1<<d
      if covered:
         pred['ng']=ng;pred['taken']=1;pred['nt']=0;pred['template']=r['pure']
         pred['threshold']=int(not(2<=d<=c or d==0))
         pred['pop']=int(d>bits)
         for cutoff in (50,65,80,90,95):
            if abs(q-.5)*100>=cutoff-50 and q!=.5:pred['post'+str(cutoff)]=int(q>.5)
         if labels:
            for p,key,v in zip(ps,['pos','carry','order','roll','aggregate'],[obs,carry,order,roll,prob],strict=True):
               pred[key]=p.step(n,v,y)
      if n<=400000:continue
      for name,answer in pred.items():
         z=counts[name];z['n']+=1;z['base']+=ng!=y;z['miss']+=answer!=y
         z['fix']+=answer==y and ng!=y;z['harm']+=answer!=y and ng==y
   return counts
def main():
 with open('heap_belief.csv','w')as f:
    print('case,capacity,rule,n,ng,miss,fix,harm,saved',file=f)
    for name in sys.argv[1:]or ['int_1_0','int_1_1','int_1_2']:
       rows=list(replay.read(name))
       for cap in [1,4,16]:
          scores=test(rows,cap,cap==4)
          for key,v in scores.items():
             print(name,cap,key,*[v[x]for x in ('n','base','miss','fix','harm')],v['fix']-v['harm'],sep=',',file=f)
          f.flush();print(name,cap,{k:v['fix']-v['harm']for k,v in scores.items()},flush=True)
if __name__=='__main__':main()
