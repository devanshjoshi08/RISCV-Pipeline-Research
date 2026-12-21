"""Verify all recorded requests in aggregate and independently model both ideal counters."""
import collections, csv, hashlib, io, itertools, lzma, sys
from pathlib import Path

widths=(4,8,16)
ms=(0,1,4,16)
def streams(w,m,H):
    block=lambda k: [0]*k+[1]
    return ([1]+block(2*w)*(H-1),
            block(2*w+1)*m+block(2*w)*H+block(2*w+H))

def ideal(w,m,H):
    """Unbounded dictionaries, exact pre-outcome suffixes, no RTL hashes."""
    h=0
    pooled,split=collections.Counter(),collections.Counter()
    def step(stream):
        nonlocal h
        miss=[0,0]
        tally=[collections.defaultdict(lambda:[0,0]) for _ in range(2)]
        for y in stream:
            x=h%(1<<w)
            eq=x==(h>>w)%(1<<w)
            for i,(tab,key) in enumerate(((pooled,x),(split,(x,eq)))):
                tally[i][key][y]+=1
                v=tab[key]
                miss[i]+=((v>=H)!=bool(y))
                tab[key]=min(2*H-1,max(0,v+(1 if y else -1)))
            h=(h*2+y)%(1<<(2*w))
        return tuple(sum(min(z) for z in counts.values()) for counts in tally),tuple(miss)
    prefix,period=streams(w,m,H)
    step(prefix)
    def checkpoint():
        return (h,pooled[0],split[(0,False)],split[(0,True)])
    assert checkpoint()==(1,1,0,H)
    for _ in range(3):
        static,adaptive=step(period)
        assert checkpoint()==(1,1,0,H)
        assert static==(m+H+1,m+H)
        assert adaptive==(m+H+1,2*m+H+1)
    return static,adaptive

def features(w,m):
    """Expected serial feature activation counts, including startup."""
    h=0
    pre,period=streams(w,m,2)
    def once(stream):
        nonlocal h
        live=[0]*6
        zeros=0
        for y in stream:
            for i,k in enumerate(widths):
                live[i]+=h%(1<<k)==(h>>k)%(1<<k)
                live[i+3]+=(h>>k)%2
            zeros+=h%(1<<(2*w))==0
            h=(2*h+y)%(1<<64)
        return len(stream),tuple(live),zeros
    rows=[once(pre)]+[once(period) for _ in range(4)]
    start=h
    assert once(period)==rows[-1] and start==h
    n,f,z=rows[-1]
    assert n==(m+3)*(2*w+2)-1 and z==f[widths.index(w)]==2*m+5
    assert f[3:]==(m+3,)*3
    return rows

def audit():
    for w,m,H in itertools.product((1,2,4,8,16,32),ms,(2,3,4,5,8,16)):
        ideal(w,m,H)
    data=(Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else
          lzma.decompress(Path(__file__).with_name('records.csv.xz').read_bytes()))
    assert hashlib.sha256(data).hexdigest()=='efe8cd52170e1a19758948017a31183e5a9c38974259dd3df45b427e7c5fe13b'
    rows=csv.reader(io.StringIO(data.decode()))
    header=next(rows)
    assert len(header)==31
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(header[:4]+['static_pool','static_Q','adaptive_pool','adaptive_Q',
                                 'first_stable_counts_period']+header[5:])
    for gap,w,m,mode in itertools.product((4,5),widths,ms,range(3)):
        expected=features(w,m)
        last=None
        for p in range(-1,1536):
            r=tuple(map(int,next(rows)))
            assert r[:5]==(gap,w,m,mode,p) and len(r)==len(header)
            assert min(r[5:])>=0
            n,err,alloc=r[5:8]
            uses,wrong=r[14:20],r[20:26]
            zero,hit,picked,longer,other=r[26:]
            assert (n,r[8:14],zero)==expected[min(p+1,4)]
            assert n==sum(uses) and alloc<=err==sum(wrong)
            assert all(f<=t for f,t in zip(wrong,uses))
            assert picked<=hit<=zero and picked+longer<=zero
            assert err-zero<=other<=min(n-zero,err)
            assert picked<=uses[widths.index(w)+1] and longer<=sum(uses[widths.index(w)+2:])
            if p>=512:
                assert alloc==picked==other==0 and longer==zero and err==wrong[-1]
                assert p==512 or last==r[5:]
            if last!=r[5:]:
                stable=p
                last=r[5:]
        static,adaptive=ideal(w,m,2)
        assert stable<=512
        writer.writerow(r[:4]+static+adaptive+(stable,)+last)
    assert next(rows,None) is None

if __name__=='__main__':
    assert __debug__
    audit()
