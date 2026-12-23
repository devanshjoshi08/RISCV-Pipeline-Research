"""Exact linear transforms for combining P[g] and P[g+1] in a folded ring."""
from itertools import chain
from math import ceil
import csv,sys
L=(3,5,7,9,11,13,16,19,22,26,31,36,43,50,60,70,83,98,116,136,161,190,225,265,369,515,718,1000)
W=(23,13,14)
def matrix(m,widths):
    rows=[]
    for width in widths:
        rows.extend(sum(1<<z for z in range(j,m,width))for j in range(width))
    return rows
def apply(rows,x):
    r=0
    while x:
        bit=x&-x;x-=bit
        r^=rows[bit.bit_length()-1]
    return r
def gaussian(rows):
    basis={};ker=[]
    for i,x in enumerate(rows):
        c=1<<i
        while x:
            j=x.bit_length()-1
            if j in basis:
                r,m=basis[j];x^=r;c^=m
            else:basis[j]=x,c;break
        if not x:ker.append(c)
    return basis,ker
def solve(basis,target):
    c=0
    while target:
        x,m=basis[target.bit_length()-1]
        c^=m;target^=x
    return c
def selectors(rows,m):
    basis,kernel=gaussian(rows)
    assert len(basis)==m and len(basis)+len(kernel)==len(rows)
    # Prune disjoint variables for joint search. More than 17 spare rows
    # uses a greedy bound, marked in the output.
    masks=[solve(basis,1<<i)for i in range(m)]
    method='exact' if len(kernel)<=17 else 'greedy'
    if method=='exact':
        ker=[0]
        for v in kernel:ker+= [w^v for w in ker]
        masks=[min((x^k for k in ker),key=int.bit_count)for x in masks]
    else:
        pool=[x^y for x in kernel for y in kernel+[0]if x!=y]
        for j,v in enumerate(masks):
            while True:
                u=min((p^v for p in pool),key=int.bit_count)
                if u.bit_count()>=v.bit_count():break
                v=u
            masks[j]=v
    assert all(apply(rows,x)==1<<i for i,x in enumerate(masks))
    return masks,method
def footprint(lengths,k,q):
    # All raw groups needed to supply every expiring symbol during frame g.
    # Group g itself is live and is handled in a separate current register.
    raw={(n-i+k-1)//k for n in lengths for i in range(k)}-{0}
    anchors={0}|raw|{v-1 for v in raw}
    # Current frame g floor(t/k) may be nearly full at the newest position.
    # The oldest P[h] must precede or equal the oldest event's earliest raw index.
    words=ceil((max(lengths)+q)/k)+1
    return raw,anchors,words
def modulo(reads,cap):
    for b in range(len(reads),max(reads)+2):
        if len({k%b for k in reads})==len(reads):
            yield b,b*ceil(cap/b)
def scan():
    wr=csv.writer(sys.stdout)
    wr.writerow('k bits m residual row raw_groups prefix_groups slots ring_bits banks padded_bits ideal_one_frame_read avg_terms max_terms exact'.split())
    for k in [4,5,6,7,8,9,10,11,12,14,16,20,24,32]:
        n=5*k
        raw,pre,num=footprint(L,k,128)
        for m in sorted({min(z,n)for z in [23,32,35,40,45,48]}):
            rows=matrix(m,W)
            sel,method=selectors(rows,m)
            cnt=[r.bit_count()for r in sel]
            bsize=50+n-m
            b,physical=min(modulo(pre,num),key=lambda p:(p[1],p[0]))
            wr.writerow([k,n,m,n-m,bsize,len(raw),len(pre),num,num*bsize,b,physical*bsize,len(pre)*50+len(raw)*(n-m),round(sum(cnt)/m,2),max(cnt),method])
if __name__=='__main__':scan()
