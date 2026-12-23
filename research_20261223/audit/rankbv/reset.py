"""Exact finite repeated generation on tiny integer ticket channels."""
from probe import *
from fractions import Fraction as F
import json
def matrix(path):
 rows=json.load(open(path));q={tuple(x):tuple(a)for x,a,b in rows};p={tuple(x):tuple(b)for x,a,b in rows}
 return q.__getitem__,p.__getitem__
def markov(x):return (0,2) if not x or not x[-1] else (1,1)
def fair(x):return (1,1)
def result(q,p,n,k,scheme,repeat=False):
 T=sum(q(()));a=len(q(()))
 @functools.lru_cache(None)
 def solve(out,rows,tail):
  if len(out)==n:return Counter({(out,0,0):F(1)})
  m=min(k,n-len(out));nextstate=Counter();weight=1
  decks=[]
  for Q,x,u in rows:
   choices=range(Q[x]) if u is None else [u]
   weight*=len(choices);decks.append(choices)
  decks+=[range(T)]*(m-len(rows));weight*=T**(m-len(rows))
  for deck in product(*decks):
   active=[];targets=[];prior=out
   for j,u in enumerate(deck):
    if j<len(rows):row=rows[j][:2]+(u,)
    else:row=sample(tail if repeat and tail else q(prior),u)
    active.append(row);targets.append(p(prior));prior+=(row[1],)
   emit,left,full=step(active,targets)
   M=N=1;carried=[];cost=0
   for j,((Q,x,u),P) in enumerate(zip(active,targets)):
    if j>=len(emit):
     P0,y,d=left[j-len(emit)];assert P0==P
     remap=scheme.startswith('all') or (scheme.startswith('up') and P[y]>Q[y]) or (scheme.startswith('changed') and x!=y)
     if scheme.startswith('amb'):
      src={mapping(P,Q).get((y,v),(y,v))[0]for v in range(N*P[y]//M,P[y])}
      assert x in src
      remap=len(src)>1
     if 'last' in scheme and j==m-1:remap=False
     if 'two' in scheme and j>=m-2:remap=False
     if 'end2' in scheme and j>=n-len(out)-2:remap=False
     if P[y]==1:remap=False
     cost+=remap
     carried.append((P,y,None if remap else d))
    M*=Q[x];N=min(M,N*P[x])
   nextstate[out+emit,tuple(carried),targets[-1] if repeat else (),cost]+=1
  ans=Counter()
  for (y,last,seed,cost),mass in nextstate.items():
   for (z,it,v),prob in solve(y,last,seed).items():ans[z,it+1,v+cost]+=F(mass,weight)*prob
  return ans
 distribution=solve((),(),())
 assert sum(distribution.values())==1
 emitted=Counter();nfe=F(0);resets=F(0)
 for (y,k1,r),prob in distribution.items():
  emitted[y]+=prob;nfe+=prob*k1;resets+=prob*r
 tv=F(0);diff=[]
 for y in product(range(a),repeat=n):
  wanted=F(math.prod(p(y[:i])[y[i]]for i in range(n)),T**n)
  if emitted[y]!=wanted:diff.append((y,emitted[y],wanted));tv+=abs(emitted[y]-wanted)
 return tv/2,nfe,resets,diff
if __name__=='__main__':
 print('mode tv nfe resets')
 for kind in ['carry','changed','all','all-last','up','up-last','amb','amb-last','amb-end2','amb-two']:
  print(kind,*result(fair,markov,4,4,kind)[:3])
 print('initial all 16 tapes')
 for d in product(range(2),repeat=4):
  y,t=run(fair,markov,4,4,d,True)
  print(''.join(map(str,d)),''.join(map(str,y)),[(e[3],[(x,u)for q,x,u in e[4]]) for e in t])
