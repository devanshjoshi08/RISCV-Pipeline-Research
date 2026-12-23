"""Analytical data movement and topology, not implemented predictor timing.
Addresses are physical circular positions unless explicitly marked relative.
No pipeline registers, wire, control, decoder, or timing inference.
"""
import csv,math
from collections import Counter
from functools import lru_cache
from residue import L,W,B
import residue_cost as c
import residue_buffers as b
from pathlib import Path
lg=c.bits
ceil=math.ceil
@lru_cache(None)
def circular(n,targets):
    """Sparse cyclic barrel, minimizing area over binary stage permutations."""
    m=lg(n);start=sum(1<<(a%n) for a in set(x%n for x in targets))
    mask=(1<<n)-1;groups=[start]+[0]*((1<<m)-1);cost=[0]*(1<<m)
    for u in range(1,1<<m):
        i=u&-u;v=groups[u^i]
        groups[u]=v|((v<<i)&mask)|(v>>(n-i))
        cost[u]=min(cost[u^j]+groups[u^j].bit_count() for j in (1<<z for z in range(m))if u&j)
    return cost[-1],m
def geometry(k,s,n,banks):
    count=ceil(127/k)+1;w=k*B
    taps={l-d for l in L for d in range(k)if l>d}
    words=sorted({ceil((l-d)/k)for l in L for d in range(k)})
    support=taps|set(range(1,L[s-1]+1))
    assert {ceil(v/k) for v in support}<=set(words)
    assert n>=ceil(L[-1]/k)+count
    assert n%banks==0 and n//banks in (1,2)
    assert {d for d in range(n)if d%banks==0 and d}==set(range(n))-{(a-b)%n for a in words for b in words}
    # Broadcast to the aligned selected destination from a bank barrel.
    steering,depth=circular(banks,tuple(v%banks for v in words))
    if n//banks==2:steering+=banks;depth+=1
    steering*=w
    # Distinct raw prestate and correction taps from unaligned ring.
    # Every selected age a means x[t-a] at requested event t.
    raw=set(range(1,L[s-1]+1))
    for l in L[s:]:raw.update(range(l,l+k))
    assert len(raw)==len(support)
    physical,dd=circular(n*k,tuple(raw))
    relative,rd=b.ordered(tuple(raw),1,127)
    # Kth outgoing vector lets a packed row also advance a corrected lane.
    stages=Counter(ceil((age-max([0]+[l for l in L if l<age]))/k)for age in range(1,L[s-1]+1))
    prefill=B*sum(key*size for key,size in stages.items())
    c.barrel=b.ordered
    cfg=next(c.models())
    pack=c.chart(cfg,128,k,s,'pack')
    sparse=c.chart(cfg,128,k,s,'periodic')
    row=pack[8]+(len(L)-s)*B
    assert row==len(support)*B+(len(L)-s)*50+(k-1)*B
    assert pack[11]==sparse[11]
    # One active and one prefetched prior-word bundle for each streaming
    # client. Latest word (-1) supplied from active prefix, no duplicate.
    # Front active holds its anchor. Plain trainer needs only expiring taps.
    # Include one 1400b rolling trainer state. Current live state is common.
    a=(len(L)-s)*50;t=len(taps)*B;u=len(support)*B
    active=u+a+w;pref=u-w
    train=1400+2*t
    trainer_bypass=1400+2*(u+a)
    ooo=4*(u+a+w+lg(n)+1)
    common=n*w+count*a
    # XOR/AND numbers omit post-recovery corrected rolling update everywhere.
    # Flop readout from R anchors and cold ring steer occur in parallel.
    yield k,s,n,banks,len(words),t,u,a,count,n*w,count*a,active,pref,train,trainer_bypass,ooo,common,common+active+pref+train,common+active+pref+ooo,\
       (len(words)-2)*w,len(words)*w+a,row,count*row+prefill,\
       steering,depth,steering+pack[12]+a*(count-1),max(depth,lg(count))+pack[-1],\
       B*physical+(count-1)*a+a*lg(k),dd+max(c.prefix(cfg.lengths[:s],cfg.widths[:s])[1],sparse[15]-7),\
       B*relative+(count-1)*a+a*lg(k),sparse[-1],pack[11],pack[13]
def rows():
 for cfg in ((8,18,142,71),(16,21,72,72),(32,24,40,40)):
    yield from geometry(*cfg)
def common():
 n=1128
 rr,dd=circular(n,tuple(range(1000)))
 xi,xd=c.prefix(tuple(5*x for x in L),tuple(W for _ in L))
 print('raw ring',n*5,'mux',rr*5,'xor',xi,'depth',dd+xd)
 s=[0]+list(L)
 nb=next(n for n in range(29,1000)if len({a%n for a in s})==len(s))
 print('classic interleaved',nb,ceil(n/nb),nb*ceil(n/nb)*5)
def activity():
 """One explicit stream configuration, excluding rollover and drain tails.
 Read counts are requests, not energy. Ordinary prediction/training reads
 charged for all control events. Raw requested bits count each aligned word.
 """
 for k,s,n,banks in ((8,18,142,71),(16,21,72,72)):
    for bypass in ((0,2) if k==8 else (0,)):
       z=sum((Counter({k:int(v)for k,v in row.items()if k!='case'}) for row in csv.DictReader(open('traffic_v2.csv'))if
              tuple(int(row[f])for f in 'Q lag W burst delay recovery hidden consume cache group'.split())==(128,64,32,0,2,1,2,1,bypass,k)),Counter())
       nwords=len({ceil((l-d)/k)for l in L for d in range(k)})
       a=(len(L)-s)*50
       issued=z['issued'];R=z['repairread'];P=z['predictread'];T=z['trainread']
       forward=(nwords-2)*k*B*P
       train=(nwords-2)*k*B*T
       # Conservative full current word for each cold redirect.
       repair=nwords*k*B*R
       anchor=a*(R+T*int(bypass!=0))
       writes=a*z['groupstart']+k*B*z['writes']
       print('K',k,'bypass',bypass,'issued',issued,'reads',P,T,R,'writes raw/anchor',z['writes'],z['groupstart'],
          'bits/issued',*[round(q/issued,2)for q in (forward,train,repair,anchor,writes)])
       print('scalar baselines rawread/event, checkpoint write/event, extra scalar reads/event for retirement and correction',
             B*len(L),1400,round(B*len(L)*z['training']/issued,2))
if __name__=='__main__':
 head='K S N banks words rolling_taps bundle_taps anchor R raw anchors front_active next trainer trainer_bypass cache4 base stream_total ooo_total prefetch cold packed_row pack_extra mux_steer depth_steer mux_bundle depth_bundle mux_direct depth_direct mux_rel depth_rel xor and'.split()
 common()
 with open('residue_compare.csv','w')as f:
    out=csv.writer(f);out.writerow(head)
    for r in rows():
       assert len(r)==len(head)
       print(dict(zip(head,r)));out.writerow(r)
 activity()
