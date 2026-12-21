"""Design-time synthesis for affine feature maps with a fixed row function.

Each input column is an integer with row bits low, then tag bits.
The constant is immaterial. Returned pairs are (feature bit, tag bit).
"""
from collections import Counter
import csv, sys, itertools

def add(basis,x):
    while x:
        i=x.bit_length()-1
        if i not in basis:
            basis[i]=x
            return True
        x^=basis[i]
    return False

def span(xs):
    basis={}
    for x in xs:add(basis,x)
    return basis

def solve(cols,r,t):
    assert r>=0 and t>=0 and all(0<=x<1<<(r+t) for x in cols)
    # Restrict feature extraction to the independent input coordinates on the kernel.
    n=len(cols)
    components=span(sum(((x>>j)&1)<<i for i,x in enumerate(cols)) for j in range(r+t))
    inputs=[i for i in range(n) if add(components,1<<i)]
    image=span(cols)
    tags=[i for i in range(t) if add(image,1<<(r+i))]
    if len(tags)<len(inputs):return None
    return list(zip(inputs,tags))

def apply(cols,r,pairs):
    out=list(cols)
    for i,j in pairs:out[i]^=1<<(r+j)
    return out

def verify(cols,r,t):
    p=solve(cols,r,t)
    a=len(span(cols))
    q=len(span(x&((1<<r)-1) for x in cols))
    n=len(cols)
    assert (p is None)==(n>t+q)
    if p is not None:
        new=apply(cols,r,p)
        assert len(p)==len({j for _,j in p})==n-a
        assert all((x^y)>>r<<r==x^y for x,y in zip(new,cols))
        assert len(span(new))==n
        assert len(span(x^y for x,y in zip(new,cols)))==n-a
    return p

def soom(seed,age):
    x=seed|(seed<<12)|((seed&255)<<24)
    x^=(96^age)<<24
    d=x^((x>>1)|((x&1)<<31))
    return ((x^(x>>8)^(x>>16)^(x>>24))&255)|(((d^(d>>9)^(d>>18)^(d>>27))&511)<<8)

def toy():
    # Exhaust all matrices through 4 x 4 with every partition of their outputs.
    for n,m in itertools.product(range(1,5),repeat=2):
        for r in range(m+1):
            counts=Counter()
            for cols in itertools.product(range(1<<m),repeat=n):
                p=verify(cols,r,m-r)
                counts[-1 if p is None else len(p)]+=1
            for k in sorted(counts):yield (n,r,m-r,k,counts[k])

def example():
    cols=[soom(1<<i,0)^soom(0,0) for i in range(12)]
    cols.extend(soom(0,1<<i)^soom(0,0) for i in range(5))
    p=verify(cols,8,9)
    assert len(p)==2
    # Bit-coordinate order can choose a different minimum repair. Verify the RTL point too.
    rtl=[(0,0),(14,1)]
    assert len(span(apply(cols,8,rtl)))==17
    print('Ordered solver pairs',p,'Implemented pairs',rtl,file=sys.stderr)
    return p

if __name__=='__main__':
    assert __debug__
    example()
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['features','row_bits','tag_bits','minimum_edits_or_minus_one','matrices'])
    out.writerows(toy())
