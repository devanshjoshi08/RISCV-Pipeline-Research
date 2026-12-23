"""Bit-exact symbolic test on every input vector of two TAGE geometries.

Assign one basis bit per input lane. XOR and permutation now evaluate a
linear circuit for all possible histories in one pass. The snapshots have
no side inputs. The shared raw ring remains needed for subsequent updates.
"""
from residue import L,W,rank,matrix
from collections import Counter
from math import ceil
import csv
def rotate(x,s):
 s%=len(x)
 return x[-s:]+x[:-s]
def fold(x,w):
 y=[0]*w
 for i,v in enumerate(x):y[i%w]^=v
 return y
def xor(*parts):
 out=[0]*len(parts[0])
 for p in parts:
    assert len(p)==len(out)
    for j,v in enumerate(p):out[j]^=v
 return out
def recover_leg(hints,way):
 if not hints:return []
 ref=0
 for x in hints[0]:ref^=x
 value=[hints[0]]
 for p in range(1,len(way)):
   last=ref
   for x in hints[p]:last^=x
   value.append(hints[p]+[last])
 return value
def geometry(name,L,W,B,K,Q):
 # The short-vs-anchor split follows adjacent history gaps, independently
 # of any trace observations.
 gaps=[y-x for x,y in zip((0,)+L,L)]
 # For the two geometries the joint fold rank is sum(widths)-(#widths-1).
 quad=sum(W)-len(W)+1
 for u in range(1,quad+3):
    assert rank(r for w in W for r in matrix(u,w,0))==min(u,quad)
 cut=B*(K-1)+quad
 s=next((i for i,g in enumerate(gaps) if B*g>cut),len(L))
 assert all(B*g>=cut for g in gaps[s:])
 a=L[s-1] if s else 0
 raw={i:[1<<((i+L[-1])*B+j) for j in range(B)] for i in range(-L[-1],K-1)}
 def prefix(t,n):
    return [v for i in range(1,n+1) for v in raw[t-i]]
 def state(t):
    return [[fold(prefix(t,n),w) for w in W] for n in L]
 # Prefill from ordinary tap exposures. The row is not allowed to inspect
 # an arbitrary earlier raw history at the instant the checkpoint opens.
 short=[0]*(a*B)
 fill=Counter();writes=Counter();ports=set()
 for age in range(1,a+1):
    src=max(z for z in (0,)+L if z<age)
    t=src-age
    cls=(-t-1)//K
    assert t<0 and src in (0,)+L
    value=raw[t-src]
    short[(age-1)*B:age*B]=value
    fill[cls]+=B;writes[t%K]+=B
    ports.add((t%K,cls))
 original=state(0);slices=[];data=list(short)
 for j in range(s,len(L)):
    segment=[original[j][0]]+[x[:-1] for x in original[j][1:]]
    assert recover_leg(segment,W)==original[j]
    slices.append(segment)
    for x in segment:data+=x
 writes[0]+=quad*(len(L)-s)
 tape={}
 for t in range(K-1):
    tape[t]=[raw[t]]+[raw[t-n] for n in L[s:]]
    for x in tape[t]:data+=x
    writes[t]+=B*(1+len(L)-s)
 count=0;ref_rows=[]
 for d in range(K):
    early=[v for t in reversed(range(d)) for v in tape[t][0]]+short
    want=state(d)
    for j,n in enumerate(L):
       saved=recover_leg(slices[j-s],W) if j>=s else None
       for z,w in enumerate(W):
          ref_rows+=want[j][z]
          if j<s:y=fold(early[:B*n],w)
          else:
             y=saved[z]
             for t in range(d):
                new=fold(tape[t][0],w)
                old=fold(tape[t][1+j-s],w)
                y=xor(y,rotate(new,-B*(t+1)),rotate(old,B*(n-1-t)))
             y=rotate(y,d*B)
          assert y==want[j][z]
          count+=w
 row=len(data)
 exact=B*(K-1)+sum(min(B*g,cut) for g in gaps)
 observed=rank(ref_rows)
 assert row==rank(data)==observed==exact==sum(writes.values())
 groups=ceil((Q+K-1)/K)
 padding=sum((cls+1)*n for cls,n in fill.items())
 quota=groups*row+padding
 joint=B*(Q-1)+sum(min(B*g,B*(Q-1)+quad) for g in gaps)
 return [name,Q,K,s,a,len(L)*sum(W),row,observed,count,joint,groups,padding,quota,quota*100/(Q*len(L)*sum(W)),sum(writes.values())/K,max(writes.values()),len(fill)+1]+[writes[i] for i in range(K)]
def main():
 old=(3,8,12,17,33,35,67,97,138,196,330,517,1193,1742,1930)
 assert len({n%19 for n in (0,)+old})==16
 with open('residue_min.csv','w') as f:
    out=csv.writer(f)
    out.writerow('case Q K short symbols full row rank basis_outputs joint_rank groups prefill_padding storage pc_of_full average peak banks lane0 lane1 lane2 lane3 lane4 lane5 lane6 lane7'.split())
    for name,l,w,b,qs in [('ng28',L,W,5,[32,64,128]),('badgr11',old,(11,),1,[20,64,128])]:
       for q in qs:
          v=geometry(name,l,w,b,8,q);out.writerow(v)
          print(*v)
if __name__=='__main__':main()
