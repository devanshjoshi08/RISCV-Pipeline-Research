"""Constructive mux and XOR networks. Counts exclude routing, decode, fanout,
wire, pending-write bypass, pulse timing, code, and prediction tables."""
from phr import *
from functools import lru_cache
import math, itertools
from pathlib import Path
def lg(x):
    return (x-1).bit_length()
def support(n,offsets):
    return sum(1<<(p%n) for p in set(z%n for z in offsets))
def cyclic(n,mask,j):
    return ((mask<<j)|(mask>>(n-j)))&((1<<n)-1)
def ring_cost(n,want,step=1):
    # For each desired output i read bit (i + step * shift) mod n.
    # Dynamic programming over orders of binary mux stages.
    depth=lg(n//step)
    start=support(n,want)
    states={0:(0,start,())}
    for use in range(1,1<<depth):
        opts=[]
        for i in range(depth):
            if not((1<<i)&use):continue
            prev,mask,order=states[use^(1<<i)]
            nxt=mask|cyclic(n,mask,step<<i)
            opts.append((prev+mask.bit_count(),nxt,order+(i,)))
        assert len({a[1] for a in opts})==1
        states[use]=min(opts)
    cost,_,order=states[(1<<depth)-1]
    return cost,depth,order
def tree_cost(pairs):
    cells=set()
    ids={}
    def xor(group):
        # Ordered balanced tree with prefix sharing of equal subtrees.
        if len(group)==1:return group[0]
        mid=1<<(lg(len(group))-1)
        i,j=xor(group[:mid]),xor(group[mid:])
        if (i,j) not in ids:ids[i,j]=10000+len(ids)
        return ids[i,j]
    deepest=0
    for n,w in pairs:
        for bit in range(w):
            terms=tuple(range(bit,n,w))
            xor(terms)
            deepest=max(deepest,lg(len(terms)))
    return len(ids),deepest
def cold_model(label,n,m,bits,s,q):
    s=set(s)
    assert n==2*m and all(len({(i-j)%m for j in s})==len(s) for i in range(m))
    for drop in (False,True):
        a=s-{0} if drop else s
        assert len({x%m for x in a})==len(a)
        pair=a|{(x+1)%n for x in a}
        diff={(x-y)%n for x in pair for y in pair}
        assert len(diff)==n
        for delta in range((q-1+7)//8+1):
            r={(i+delta)%n for i in a}
            both=r|a
            conflict=len(both)-len({x%m for x in both})
            assert conflict==sum((x+delta+m)%n in a for x in a)
            yield label,n,m,bits,int(drop),len(a),len(pair),len(diff),delta,len(a&r),len(both),conflict
def word_cost(n,bits,s):
    # Direct cyclic approach lets either ring row feed a request.
    cost,d,order=ring_cost(n,s)
    # Decomposed approach selects the desired row in each two-deep bank, then rotates banks.
    m=n//2
    assert len({x%m for x in s})==len(s)
    bm,bd,bo=ring_cost(m,[x%m for x in s])
    return bits*cost,d,bits*(bm+m),bd+1
def steering():
    rows=[]
    for name,n,bits,pos in [('NG',142,40,NG),('xs0',34,16,S),('xs2',34,16,S|{4,5})]:
        for k,s in (('all',pos),('drop0',set(pos)-{0})):
            rows.append((name,k,n,bits,len(s),bits*len(s),*word_cost(n,bits,s)))
    return rows
def topology():
    # A path stage has one binary mux, XOR or AND gate. Array internals other than
    # an explicit flop-selection model, decode and physical wires are excluded.
    all_xo,all_dep=tree_cost(PAIRS)
    rawmux,rd,_=ring_cost(532,range(384),2)
    fast={p for m in AGES for p in (m-1,m-2)}
    fm,fd,_=ring_cost(532,fast,2)
    yield ('raw_circular',532,0,384,rawmux,0,0,rawmux,all_xo,0,rd,rd+all_dep,fm,fd)
    # Relative-advance input: updated 532-bit shift bank, selected by relative age
    # up to 66 taken symbols. Excludes rollback of shift bank and its write activity.
    rel=532
    advance=66
    @lru_cache(None)
    def shift_cost(n,bits,width):
        # range of outputs stays dense, carry extra unused positions through each layer
        return sum(n+((1<<i)-1)*width for i in range(bits))
    relmux=shift_cost(384,lg(advance+1),2)
    yield ('raw_relative_ideal',rel,0,384,relmux,0,0,relmux,all_xo,0,lg(advance+1),lg(advance+1)+all_dep,0,0)
    # Raw aligned blocks, all 24 prior words and current word. Cheap compositional comparator.
    whole,d,_=ring_cost(34,range(25))
    lens=shift_cost(384,3,2)
    yield ('raw_aligned',544,0,400,16*whole,0,lens,16*whole+lens,all_xo,0,d,d+3+all_dep,'','')
    for label,limit,ss in [('xs0',56,S),('xs2',109,S|{4,5})]:
        d=limit-A
        anchor_pairs=[(h,w) for h,w in PAIRS if h>limit]
        L=len(set(h for h,w in anchor_pairs))
        anchor=sum(w for h,w in anchor_pairs)
        short_xo,short_depth=tree_cost([(h,w) for h,w in PAIRS if h<=limit])
        # Actual selected taps for a single forward transition.
        hmax=14
        deltas=(L+1)*hmax
        # Delay inserted/exiting symbols under independent one-hot gates.
        gates=deltas
        # XOR each delta and a final 13-bit patch into each long fold.
        long_xo=len(anchor_pairs)*(2*hmax+A)
        # Maximum 1 anchor plus up to 2 inserted and 2 expired per position, then rotate and add patch.
        rep_depth=max(lg(1+2*math.ceil(hmax/w)) for h,w in anchor_pairs)
        # Rotation of output and selected short raw window in parallel.
        inner=shift_cost(d,3,2)+3*anchor
        # Number of MUXes choosing aligned short prefix / patch-stable pair for all outgoing taps.
        shifts=shift_cost(d,3,2)+sum(shift_cost(2,3,2) for _ in range(L))
        outdep=3
        for org in ('barrel','bank','captured'):
            direct,lag,bank,blag=word_cost(34,16,ss)
            if org=='captured':
                # Packed self-contained row: short stable window, seven 2-bit emitted pairs,
                # eight 2-bit outgoing pairs at every longer history, anchor folds.
                payload=d+14+16*L
                m=(R-1)*payload
                wm=payload
                lag=lg(R)
                storage=R*(payload+anchor)
                physical=532
                # Continuous forward path reads incoming endpoints out of raw ring.
                forw,fw=fm,fd
            else:
                m=direct if org=='barrel' else bank
                if org=='bank':lag=blag
                wm=len(ss)*16
                storage=R*anchor
                physical=544
                # Once cached, a frame supplies every outgoing pair by phase-lane select.
                forw,fw=shifts,outdep
            am=(R-1)*anchor
            total=max(lag+3+short_depth,max(lag+1,lg(R))+rep_depth+3+1)
            yield (label+'_'+org,physical,storage,wm+anchor,m,am,inner,m+am+inner,
                   short_xo+long_xo,gates,lag,total,forw,fw)
NG={0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,17,20,21,23,24,28,29,33,34,46,47,64,65,89,90,125}
def save(filename,cols,data):
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
    with (out/filename).open('w') as f:
        c=csv.writer(f,lineterminator='\n')
        c.writerow(cols.split());c.writerows(data)
if __name__=='__main__':
    checks=[('ng',142,71,40,NG,128),('xs0',34,17,16,S,64),('xs2',34,17,16,S|{4,5},64)]
    save('conflicts.csv','model words banks width drop0 offsets union01 difference_count phase_delta shared total_words conflicts',
        (v for row in checks for v in cold_model(*row)))
    save('steer.csv','model lanes words width offsets frame_bits direct_mux direct_depth bank_mux bank_depth',steering())
    save('topology.csv','model ring_bits extra_bits read_bits outer_mux anchor_mux local_mux all_mux xor and steer_depth output_depth forward_mux forward_depth',topology())
