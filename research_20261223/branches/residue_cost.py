"""Structure-only models for exact folded history recovery.

These count constructive XOR2/MUX2/AND2 networks (no cell, fanout,
wire, clock, or energy model). Offset decode and storage-array internals
are not in depth; reading independent arrays in parallel is assumed.
"""
from residue import L,W
from collections import namedtuple
import csv,itertools,math,functools
Model=namedtuple('Model','name lengths widths maximum variable')
def models():
 yield Model('ng28',tuple(x*5 for x in L),tuple(W for x in L),5,False)
 # Pinned cbp2016_tage_sc_l_192kb.h. Discard lengths unused by both ways.
 old=tuple(int(6*500**(i/17)+.5) for i in range(18))
 live=[i for i in range(18) if i not in (1,3,14,16)]
 yield Model('tage192',tuple(old[i] for i in live),tuple((11,10,9) if i<6 else (11,14,13) for i in live),3,True)
 # BOOM uses direct folded global history. A short-history control only.
 yield Model('boom-shape', (2,4,8,16,32,64),((7,),(7,),(8,),(8,),(7,9),(7,9)),1,False)
def bits(n):
 return (max(1,n)-1).bit_length()
@functools.lru_cache(None)
def prefix(lengths,widths):
 # Unique balanced XOR2 gates shared across requested lengths of
 # the same residue. This is one constructive sharing schedule.
 seen=set();depth=0
 def add(w,r,n):
    if n<2 or (w,r,n) in seen:return
    seen.add((w,r,n))
    half=1<<bits(n)-1
    add(w,r,half);add(w,r+half*w,n-half)
 for n,ways in zip(lengths,widths):
    for w in ways:
       for r in range(min(n,w)):
          m=(n-r+w-1)//w;depth=max(depth,bits(m));add(w,r,m)
 return len(seen),depth
@functools.lru_cache(None)
def barrel(positions,step,limit):
 # One MUX2 level per offset bit. Sparse output taps can share subtrees.
 # Here use the naturally ordered levels, not a minimum-area network.
 depth=bits(limit+1);n=set(positions);cost=0
 for i in range(depth):
    cost+=len(n)
    n|={p+step*(1<<i) for p in n}
 return cost,depth
def chart(cfg,q,k,s,scheme):
 N,W,B=cfg.lengths,cfg.widths,cfg.maximum
 flat=sum(map(sum,W));short=N[s-1] if s else 0
 long=sum(map(sum,W[s:]));groups=(q+k-2)//k+1
 d=B*(k-1)
 substep=1 if cfg.variable else B
 shifts=d//substep
 raw_age=(q-1)*B//substep
 # A raw ring with enough labels to cover the oldest legal state is common.
 canon=N[-1]+B*q
 xo,shdepth=prefix(N[:s],W[:s])
 lgdepth=0;mx=0;gates=0;rawread=0;row=0;write=0;extra=0
 if scheme=='snap':
    groups=q;row=flat;write=row
 elif scheme=='raw':
    assert s==len(N)
    mx,dep=barrel(tuple(range(N[-1])),substep,raw_age)
    shdepth+=dep;rawread=N[-1]
 else:
    if k==1:assert scheme=='pack'
    lg_n=len(N)-s
    rows=(lg_n+1)*d if d else 0
    if scheme=='pack':
       # Store short raw prefix at the anchor and append each lane as predicted.
       row=long+short+rows
       write=row/k
       extra=bits(d+1)*(q if cfg.variable else 0)
       if s:
         a,h=barrel(tuple(range(short)),substep,shifts);mx+=a;shdepth+=h
       if lg_n and d:
         mx+=long*bits(shifts+1)
         gates+=rows
         for ww in W[s:]:
            for w in ww:
               xo+=2*d
               lgdepth=max(lgdepth,1+bits(1+2*math.ceil(d/w))+bits(shifts+1))
    elif scheme=='periodic':
       # Fetch just the active raw taps from the same age-shifted ring.
       # This needs room to cover starts up to K-1 symbols before the oldest.
       row=long;write=row/k
       extra=d+bits(d+1)*(q if cfg.variable else 0)
       target=set(range(short))|set(range(d))
       for n in N[s:]:target.update(range(n,n+d))
       rawread=len(target);mx,dep=barrel(tuple(target),substep,raw_age)
       if s:shdepth+=dep
       if lg_n and d:
         mx+=long*bits(shifts+1);gates+=rows
         for ww in W[s:]:
            for w in ww:
               xo+=2*d
               lgdepth=max(lgdepth,max(dep+1,bits(shifts+1))+bits(1+2*math.ceil(d/w)))
    else:raise Exception(scheme)
 storage=groups*row+extra
 return [cfg.name,scheme,q,k,s,short,canon,storage,row,write,rawread,xo,mx,gates,shdepth,lgdepth,max(shdepth,lgdepth)]
def main():
 with open('residue_cost.csv','w') as f:
   out=csv.writer(f);out.writerow('shape scheme Q K short_count short_bits common_raw additional row_bits average_write_bits raw_taps xor2 mux2 and2 short_depth long_depth worst_depth'.split())
   for cfg in models():
      print(cfg.name,cfg.lengths)
      for q in (32,64,128):
         for scheme,s in [('snap',0),('raw',len(cfg.lengths))]:
            r=chart(cfg,q,1,s,scheme);out.writerow(r)
            if q==128:print(*r[1:])
         for k in (1,2,4,8,16):
            for scheme in ('pack','periodic'):
               if k==1 and scheme=='periodic':continue
               options=[chart(cfg,q,k,s,scheme) for s in range(len(cfg.lengths))]
               for r in options:out.writerow(r)
               if q==128 and k==8:
                  i=17 if cfg.name=='ng28' else min(range(len(options)),key=lambda j:options[j][7] if scheme=='pack' else options[j][-1])
                  print(*options[i][1:])
                  if scheme=='periodic':print(*options[0][1:])
if __name__=='__main__':main()
