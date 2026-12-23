"""Dimension check and footprint accounting for B22. No predictor outputs."""
from math import ceil,log2
from functools import lru_cache
from pathlib import Path
import csv
def lengths():
 mm=[]
 for i in range(36):
    v=int(3*(1000/3)**(i/35)+.5)
    mm.append(max(v,1+mm[-1] if mm else 0))
 return tuple(mm[:7:2]+mm[8:28]+mm[29::2])
L=lengths()
W=(23,13,14)
B=5
def rank(rows):
 pivots={}
 for value in rows:
    while value:
        key=value.bit_length()
        if key not in pivots:
            pivots[key]=value;break
        value^=pivots[key]
 return len(pivots)
def matrix(n,w,age):
 # One row per folded bit among latest n raw bits, ending age
 # bits before the youngest represented suffix.
 for j in range(min(n,w)):
    yield ((((1<<(w*(1+(n-1-j)//w)))-1)//((1<<w)-1))<<(j+age))
@lru_cache(None)
def residual(bits):
 return rank(row for width in W for row in matrix(bits,width,0))
def formula(k):
 return B*(k-1)+sum(min(B*(b-a),B*(k-1)+residual(B*max(0,b-a-k+1))) for a,b in zip((0,)+L,L))
def exact(k):
 return rank(r for age in range(0,B*k,B) for n in L for w in W for r in matrix(B*n,w,age))
def height(n):
 return max(0,ceil(log2(max(1,n))))
def info(k,s,q):
 # Independent blocks, any q recorded positions can straddle one partial block.
 lanes=k-1;groups=ceil((q+k-1)/k)
 short=L[s-1] if s else 0
 base=B*short+(len(L)-s)*sum(W)
 log=B*(len(L)-s+1)
 row=base+lanes*log
 # Rough stage counts for the restoration logic after row read only.
 # Mux2 and XOR2 each one, shared 1-hot lane-enable decode not charged.
 shift=height(k)
 depth_s=(shift+height(ceil(B*short/min(W)))) if s else 0
 terms=1+2*ceil(B*(k-1)/min(W))
 depth_l=(1+height(terms)+shift) if k>1 and s<len(L) else 0
 raw_xor=sum(max(0,B*n-w) for n in L[:s] for w in W)
 # Anchor XOR plus independent incoming and outgoing deltas. Count per
 # branch with no cross-fold subexpression sharing, and barrel mux counts.
 long_xor=(len(L)-s)*2*B*(k-1)*len(W)
 short_mux=B*sum(max(short,min(short+(1<<i)-1,short+k-1)) for i in range(shift)) if s else 0
 long_mux=(len(L)-s)*sum(W)*shift
 return [k,s,short,q,groups,base,log,row,formula(k),row*groups,depth_s,depth_l,raw_xor+long_xor,short_mux+long_mux]
def main():
 print('lengths',*L)
 print('depth estimates after row read, no wiring, decode, or cell delays')
 with Path('residue.csv').open('w') as f:
    w=csv.writer(f);w.writerow('K short symbols Q groups anchor append row rank bits depth_short depth_long xor2 mux2'.split())
    for k in (1,2,4,8,16,32):
        r=exact(k)
        assert r==formula(k),(k,r,formula(k))
        opts=[info(k,s,128) for s in range(len(L)+1)]
        assert all(x[7]>=r for x in opts)
        print(f'K={k} rank={r} area',*min(opts,key=lambda x:x[7]))
        for row in opts:w.writerow(row)
        if k==8:print('proposed',*opts[17])
 print('raw W+L',B*sum(L),max(L)*B,'fold bits',sum(W)*len(L))
if __name__=='__main__':main()
