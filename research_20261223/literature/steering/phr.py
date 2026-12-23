"""XiangShan default PHR mathematics. This tests the checkpoint datapath,
not circuit timing or exact pipeline control. See README for pinned files."""
import random,csv,sys,collections
from functools import lru_cache
H=397
A=13
P=532
K=8
N=34
R=12
M=17
MASK=(1<<H)-1
LOW=(1<<A)-1
# Explicitly union PHR consumers of frontend/bpu/Parameters.scala, including MicroTage.
pairs={(n,min(n,w)) for n in [4,9,17,29,56,109,211,397] for w in [11,12,13]}
pairs|={(n,min(n,w)) for n,width in [(4,7),(8,7),(13,8),(16,8),(32,8)] for w in [width,8,9]}
pairs|={(8,7),(16,7),(5,5),(5,4),(9,9),(9,8),(9,7)}
PAIRS=sorted(pairs)
assert len(PAIRS)==33 and sum(w for n,w in PAIRS)==326
AGES=sorted({n-A for n,w in pairs if n>A})
def offsets(k):
    # Oldest pair in each effective length window over the k possible shifts.
    return {0}|{1+((m-1-i-2*d)//(2*k)) for m in AGES for d in range(k) for i in (0,1)}
S=offsets(K)
assert S=={0,1,2,3,6,12,13,24}
def anchor(g):
    return (g%N)%R
def forward(pc,target):
    # Helpers.scala pathHash
    return ((((pc>>1)&511)<<4)^(target>>2))&32767
def advance(x,y):
    return x if y is None else ((x<<2)^y)&MASK
def rot(x,j,w):
    j%=w
    return ((x<<j)|(x>>(w-j)))&((1<<w)-1)
def f(x,w):
    m=(1<<w)-1
    z=0
    while x:
        z^=x&m;x>>=w
    return z
def exact(x):
    return tuple(f(x&((1<<n)-1),w) for n,w in PAIRS)
def idx_rank(rows):
    base={}
    for a in rows:
        while a:
            i=a.bit_length()
            if i not in base:
                base[i]=a;break
            a^=base[i]
    return len(base)
def row_ranks():
    rows=[sum(1<<(2*t+j-A) for j in range(i,n,w) if j>=A)
          for t in range(K) for n,w in PAIRS for i in range(w)]
    ext=[1<<(2*t+m-i) for t in range(K) for m in AGES for i in (1,2)]
    return idx_rank(rows),idx_rank(rows+ext)
class Raw:
    # Physical circular reference, pointer interpreted relative to initial address.
    def __init__(self):
        self.raw=0
    def read(self,t,low):
        p=(-2*t)%P
        x=((self.raw|(self.raw<<P))>>p)&MASK
        return (x&~LOW)|low
    def write(self,t,x):
        p=(-2*t)%P
        # Overlay the ordinary 15 updated bits. Replay NT may rewrite unchanged bits.
        for i in range(15):
            z=1<<((p+i)%P)
            self.raw=self.raw|z if x>>i&1 else self.raw&~z
class Frame:
    def __init__(self,extra=False):
        self.ext=extra
        self.off=sorted(S|({4,5} if extra else set()))
        self.limit=109 if extra else 56
        self.anchors=[None]*R
        self.words=[0]*N
        assert len({i%M for i in self.off})==len(self.off)
    def store(self,t,low,folds,y):
        g,d=divmod(t,K)
        if not d:
            # Remove the low patch from *existing* prediction folds, align suffix to bit 0.
            self.anchors[anchor(g)]={(n,w):rot(v^f(low,w),-A,w)
              for (n,w),v in zip(PAIRS,folds) if n>self.limit}
        if y is not None:
            pair=((low<<2)^y)>>A
            assert pair<4
            shift=2*(K-1-d)
            self.words[g%N]=(self.words[g%N]&~(3<<shift))|(pair<<shift)
    def frame(self,g):
        # Words keep newest pair in low bits, in physical ring order.
        return sum(self.words[(g-o)%N]<<(16*o) for o in self.off)
    def read(self,t,low,y=None):
        g,d=divmod(t,K)
        row=self.anchors[anchor(g)]
        frame=self.frame(g)
        patch=low if y is None else ((low<<2)^y)&LOW
        h=2*d
        pre=frame>>16
        recent=frame>>(16-h)
        val=(recent<<A)|low
        x=advance(val,y)
        out=[]
        for n,w in PAIRS:
            if n<=self.limit:
                out.append(f(x&((1<<n)-1),w));continue
            m=n-A
            # Anchor rotation, current group's inserted bits, and expiring suffix.
            gone=(pre>>(m-h))&((1<<h)-1)
            added=recent&((1<<h)-1)
            z=rot(row[n,w],h,w)^f(added,w)^rot(f(gone,w),m,w)
            if y is not None:
                dropped=(recent>>(m-2))&3
                z=rot(z,2,w)^rot(dropped,m,w)^(((low<<2)^y)>>A)
            out.append(f(patch,w)^rot(z,A,w))
        return tuple(out)
def check_equations():
    assert row_ranks()==(201,207)
    for t in range(N):
        assert len({anchor(t-i) for i in range(10)})==10
    patterns=0
    for ext in (False,True):
        model=Frame(ext)
        for i in range(H+A+2*K+15+1):
            # One basis position in anchor, later low patch, later stable pairs, correction or none.
            ref=1<<i
            x0=ref&MASK
            x1=(ref>>H)&LOW
            bits=(ref>>(H+A))&65535
            y=(ref>>(H+A+16))&32767
            model.words=[0]*N
            for j in range(1,25):
                model.words[-j]=(x0>>(A+16*(j-1)))&65535
            model.store(0,x0&LOW,exact(x0),None)
            model.words[0]=bits
            for d in range(8):
                stable=((x0>>A)<<(2*d))|(bits>>(16-2*d))
                before=((stable<<A)|x1)&MASK
                assert model.read(d,x1)==exact(before)
                assert model.read(d,x1,y)==exact(advance(before,y))
                patterns+=2
    return patterns
def run(seed,q,nblocks,dual):
    rand=random.Random(seed)
    specs=[Frame(False),Frame(True)]
    raw=Raw()
    def check(entry,correction=None):
        t,x=entry
        assert raw.read(t,x&LOW)==x
        z=exact(advance(x,correction))
        for model in specs:assert model.read(t,x&LOW,correction)==z
    def emit(t,x,y):
        folds=exact(x)
        for model in specs:model.store(t,x&LOW,folds,y)
        t+=y is not None
        x=advance(x,y)
        raw.write(t,x)
        return t,x
    def h():
        return forward(rand.getrandbits(38)<<1,rand.getrandbits(38)<<1)
    phase=collections.Counter()
    train=0;ret=0;back=0;span=0;cross=0;stalls=0;late=0;maxage=0
    t=0;x=0;active=[]
    for cycle in range(nblocks):
        if active:
            # Resolve-order lookups, including at times coinciding with redirect or new groups.
            v=rand.choice(active)
            check(v);train+=1
        if active and rand.randrange(25)==0:
            cut=max(0,len(active)-rand.randint(1,20))
            entry=active[cut]
            y=None if rand.randrange(3)==0 else h()
            check(entry,y)
            phase[entry[0]%8]+=1
            ret+=1
            if y is None:back+=1
            if entry[0]%8==7 and y is not None:late+=1
            maxage=max(maxage,t-entry[0])
            t,x=emit(*entry,y)
            active=active[:cut+1]
            continue
        if rand.randrange(8)==0:
            stalls+=1;continue
        n=2 if dual and rand.randrange(2) else 1
        for i in range(n):
            if len(active)==q:
                check(active.pop(0))
            active.append((t,x))
            y=h() if i<n-1 or rand.randrange(4) else None
            cross+=i==1 and not t%8
            t,x=emit(t,x,y)
            span=max(span,t-active[0][0])
    assert len(phase)==8 and late>0
    # Fill a fresh queue at every physical phase, correct the oldest slot at maximum age,
    # and redirect again before a full replacement interval. Old speculative tails stay dirty.
    edges=0
    for start in range(8):
        while t%8!=start:t,x=emit(t,x,h())
        begin=t,x
        held=[]
        for _ in range(q):
            held.append((t,x))
            t,x=emit(t,x,h())
        assert t-begin[0]==q
        for e in held:check(e)
        for correction in (None,0,32767):
            check(begin,correction);edges+=1
        t,x=emit(*begin,h())
    return seed,q,nblocks,int(dual),train,ret,back,late,cross,stalls,span,maxage,edges
if __name__=='__main__':
    print('independent linear basis states checked',check_equations(),file=sys.stderr)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('seed max_blocks cycles dual train redirect nt_correct final_pair dual_cross idle live_span oldest_random forced_extremes'.split())
    for seed,q,d in [(37,64,False),(41,66,True)]:
        out.writerow(run(seed,q,12000,d))
