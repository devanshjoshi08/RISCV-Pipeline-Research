"""Independent algebra and test-family checks. Run from any directory with python3 -B."""
from pathlib import Path
from hashlib import sha256
import argparse, os, subprocess

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE=Path(__file__).resolve().parent


def rank(cols):
    pivots={}
    for col in cols:
        while col:
            lead=col.bit_length()
            if lead not in pivots:
                pivots[lead]=col
                break
            col ^= pivots[lead]
    return len(pivots)


def key(x,w=64,r=8):
    assert 0<=x<1<<w
    d=x^((x>>1)|((x&1)<<(w-1)))
    row=tag=0
    while x:
        row ^= x&((1<<r)-1)
        x >>= r
    while d:
        tag ^= d&((2<<r)-1)
        d >>= r+1
    return row|(tag<<r)


def D(j,r=8):
    run=(1<<r)-1
    return (run|(run<<(r+1)))<<j


def widths():
    total=0
    witnesses=0
    for r in range(2,19,2):
        s=r+1
        for w in range(3*r,257,r):
            if w%s==0:
                continue
            cols=[key(1<<i,w,r) for i in range(w)]
            assert rank(cols[1:2*r+1])==rank(cols)==2*r
            last=(w-1)%s
            for i,k in enumerate(cols):
                row=k% (1<<r)
                tag=k>>r
                row=((row<<1)|(row>>(r-1)))&((1<<r)-1)
                tag=((tag<<1)|(tag>>(s-1)))&((1<<s)-1)
                if i==0:
                    tag^=1^(1<<(w%s))
                if i==w-1:
                    tag^=(1<<last)^(1<<(w%s))
                    row^=1
                assert row|(tag<<r)==(cols[i+1] if i<w-1 else 0)
            horizon=w-2*r-1
            assert key(D(1,r),w,r)==key(D(horizon,r),w,r)==0
            total+=1
            for p in range(r+2,2*r+1):
                if w<2*p+r:
                    continue
                a=p-r-2
                i=r+1
                v=1<<(i+p)
                assert a>=0 and a+i+p<w-r and horizon-1+i<w-r
                assert i+p<w-r and a+3*r+1<w
                for bit in (0,1):
                    left=v^((1-bit)*D(i,r))
                    right=left^D(1,r)
                    for h in (left,right):
                        assert ((h>>i)&1)==1-bit and ((h>>(i+p))&1)==bit
                    assert key((left^v)<<a,w,r)==key((right^v)<<a,w,r)==0
                witnesses+=1
    print('Even-width rank and wrap checks:',total,'periodic adversary parameter triples:',witnesses)


def observe():
    # A linear identity over the 64 state bits, 8 correction bits and common input.
    # Test every basis vector with the actual cyclic adjacent fold.
    for bit in range(73):
        vector=1<<bit
        h=vector&((1<<64)-1)
        repair=(vector>>64)&255
        y=vector>>72
        q=(((h<<1)|y)&((1<<64)-1))^(repair<<56)
        old,new=key(h),key(q)
        row,tag=old&255,old>>8
        u=(new&255)^(((row<<1)&255)|(row>>7))^y
        v=(new>>8)^(((tag<<1)&511)|(tag>>8))
        syndrome=v^(key(u<<56)>>8)
        assert syndrome==(3*(h&1))^(5*(h>>63))
        assert u^(syndrome>>2)==repair
    print('Adjacent observation identity passed on all 73 input columns')


def native():
    # Observer loses position 0 at the tag wrap. The adjacent-row proof restores it.
    assert key(1)==1 and key(2**63)==128+256+65536
    assert key(D(0))==256+65536
    assert all(key(D(0)^(m<<55)) for m in range(512))
    assert all(key(D(i))==0 for i in range(1,48))
    for n in range(1,48):
        # Initial positions that can remain after n equal-key steps.
        residual=[key(1<<i) for i in range(1,64-n)]
        assert len(residual)-rank(residual)==47-n
        assert rank(D(j) for j in range(1,48-n))==47-n
    # Row-only adversary. At t=11 the mismatch with u10 is fixed for all survivors.
    for a in range(8):
        h=(1<<17)^((a&1)*257)^(((a>>1)&1)*514)^(((a>>2)&1)*(257<<8))
        assert ((h>>17)^(h>>5))&1
        assert all(key((h^(1<<17))<<t)&255==0 for t in range(12))
    for u3 in (0,1):
        for u10 in (0,1):
            for u11 in (0,1):
                for bit in (0,1):
                    h=(1<<17)^((1-u10)*514)^(bit*257)^((1^u3^u11)*(257<<8))
                    assert (h>>1)&1!=u10
                    if h&1==u11:
                        assert (h>>8)&1!=u3
    assert all(key(257<<t)&255==0 for t in range(56))
    print('Native nullity 47-n for n=1..47, 512 wrap completions, row-adversary witnesses passed')


def age(h):
    for j in range(12,64):
        if ((h>>j)^(h>>(j-12)))&1:
            return j
    return 64


def mismatch(h,j):
    return ((h>>j)^(h>>(j-12)))&1


def replay(raw,u,n):
    # Literal shift. At final time n, test whether a marker changes the top bit.
    raw=((raw<<n)|(u>>(46-n)))&((1<<64)-1)
    return 56<=age(raw)<64 and not mismatch(raw,63)


def presets():
    assert [(mismatch(d,18),mismatch(d,19)) for d in (D(1),D(2),D(1)^D(2))]==[(1,1),(0,1),(1,0)]
    assert mismatch(D(1),17)==0
    seen=set()
    roots=set()
    for q in range(4096):
        # q gives initial low bits; the continuing word is q[11] down through q[0].
        a=sum(((q>>(j%12))&1)<<j for j in range(64))
        b=a^D(1)
        assert age(a)==64 and age(b)==12
        assert mismatch(b,18)==mismatch(b,19)==1
        forced=q^(1<<11)
        # High-order bit arrives first. Every 45-symbol word tested is periodic.
        def stream(p):
            return ((p<<36)|(p<<24)|(p<<12)|p)>>2
        u=stream(forced)
        assert replay(a,u,45) and not replay(b,u,45)
        assert not replay(a,stream(q),45)
        seen.add(u>>1)
        # Length 46 lower pair. Both choices for bit 11 are tested.
        x=q
        for j,y in [(12,1),(13,1),(17,1),(18,0),(19,0),(20,0)]:
            x|=(y^((q>>(j-12))&1))<<j
        z=x^D(1)
        assert age(x)==12 and age(z)==13
        assert all(mismatch(z,j) for j in range(17,21))
        assert mismatch(x,17) and not mismatch(x,18) and not mismatch(x,19)
        roots.add(q&2047)
        for first in (0,1):
            u=stream((q&2047)|(first<<11))
            assert replay(x,u,45) and not replay(z,u,45)
        # Length 46 upper case with no natural mismatch at old position 17.
        unaligned=stream((q&1023)^((1^((q>>10)&1))<<10))
        assert replay(a,unaligned,46) and not replay(b,unaligned,46)
    assert len(seen)==4096 and len(roots)==2048
    for m in range(1,7):
        step=1<<m
        times=[next(t for t in range(128) if (max(0,a-t)-max(0,b-t))%step)
               for a in range(128) for b in range(a+1,128)]
        assert max(times)==128-step
    print('Length-limited families: 45 -> 4096, 46 -> 2048, 47 -> 1. Six countdown masks checked.')


def sat(run):
    for f,digest in PINS.items():
        assert sha256((HERE/f).read_bytes()).hexdigest()==digest,f
    marker=b'SAT proof finished - no model found: SUCCESS!'
    assert (HERE/'step.log').read_bytes().count(marker)==1
    if run:
        data=subprocess.check_output([os.getenv('YOSYS','yowasp-yosys'),'-Q','-s','step.ys'],cwd=HERE,stderr=subprocess.STDOUT)
        assert data.count(marker)==1
    print('Replayed' if run else 'Archived','one-step and 16-column SAT proof passed')


PINS={
    'step.log': 'bdc374b320c9a999dc81574ab3b055b9ed5f61ae57e98b2053dc3ac13718abb6',
    'step.ys': '4df17ff50c925a334414cdb7247ca9b4b75b631fe8781797a559c9e16c3e3a67',
    'step.sv': 'fdeb005f9ad3b4d609723fe284857f955614272b28753cba89d2bd8532d6bdbe',
}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--run',action='store_true',help='replay SAT using YOSYS or yowasp-yosys')
    args=cli.parse_args()
    sat(args.run)
    widths()
    observe()
    native()
    presets()
