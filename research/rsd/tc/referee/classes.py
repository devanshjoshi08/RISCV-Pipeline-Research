"""Independent tests by full output labels, future response vectors, and phase lists."""
from itertools import product
from functools import lru_cache

if not __debug__:
    raise RuntimeError("checks must be enabled")


@lru_cache(None)
def phases(ps, n):
    """Count unrestricted period matches. A period p>=n matches every n-bit word."""
    if max(ps, default=0) >= n:
        return 1 << n
    words = set()
    for p in ps:
        factor = ((1 << (((n+p-1)//p) * p)) - 1) // ((1 << p)-1)
        words.update((seed*factor) % (1<<n) for seed in range(1<<p))
    return len(words)


def cold(ps, caps, m):
    # For n<m count words admitting a next padded zero. At n>=m count
    # only contradictory extension predictions by periods still active.
    extra = sum(phases(ps,i)//2 for i in range(1,m+1))
    for n in range(m,max(caps)):
        active = tuple(p for p,c in zip(ps,caps) if c>n)
        extra += phases(active,n+1) - phases(active,n)
    if len(set(caps)) == 1:
        assert extra == (sum(phases(ps,i) for i in range(1,m+1))//2
                         + phases(ps,caps[0]) - phases(ps,m))
    return extra


def finite_test():
    cases = conflict = labels = 0
    for m in range(1,7):
        w = m+1
        for mask in range(1,1<<m):
            ps = tuple(i+1 for i in range(m) if mask>>i & 1)
            for caps in sorted({(w,)*len(ps), (w+2,)*len(ps),
                                tuple(w+((p+1)%3) for p in ps)}):
                h = max(caps)
                for k in range(max(ps),m+1):
                    def output(x,n):
                        lengths = []
                        for p,c in zip(ps,caps):
                            mismatches = (x ^ (x<<p)) & ((1<<n)-1) & -(1<<p)
                            stop = (mismatches & -mismatches).bit_length()-1 if mismatches else n
                            lengths.append(min(c,stop))
                        return x % (1<<(w if max(lengths)<k else m)), tuple(lengths)
                    successors = {}
                    mature = set()
                    for n in range(h+1):
                        for x in range(1<<n):
                            label = output(x,n)
                            if n==h:
                                mature.add(label)
                            adj = (output(2*x,n+1),output(2*x+1,n+1))
                            assert successors.setdefault(label,adj)==adj
                            labels += 1
                    roots = (1 << m) + ((1<<k)-phases(ps,k))*(1<<(m-k))
                    splits = sum(phases(tuple(p for p,c in zip(ps,caps) if c>i),i)
                                 for i in range(m,h))
                    expected = cold(ps,caps,m)
                    assert len(mature)==roots+splits
                    assert len(successors)==len(mature)+expected, (ps,caps,k,m)
                    cases += 1
                    conflict += int(expected>sum(phases(ps,i)//2 for i in range(1,m+1)))
    print('PASS finite and mature labels',cases,'groups',labels,'windows',
          conflict,'groups with new conflicts after M')


def nonuniform_test():
    cases = hidden = 0
    # Full future response vectors, no minimization library or graph search.
    # For the same last M bits, H-M more events erase all dependence on older bits.
    for d in (1,2,3):
        m = d+1
        w = m+1
        seeds = range(1<<d)
        for g in range(1 << (1<<d)):
            for caps in sorted({tuple(w+((i+j)%4) for i in seeds) for j in range(4)}
                               | {tuple(w+3*(i==0) for i in seeds)}):
                h = max(caps)
                def rule(x):
                    return (g >> (x%(1<<d))) & 1
                def label(x):
                    span = next((i for i in range(d,h)
                                 if rule(x>>(i-d)) != (x>>i)&1),h)
                    return x%(1<<m), min(caps[x%(1<<d)],span)
                lut = [label(x) for x in range(1<<h)]
                probe = [(j,v) for j in range(h-m+1) for v in range(1<<j)]
                online = len({tuple(lut[((x<<j)|v)%(1<<h)] for j,v in probe)
                              for x in range(1<<h)})
                # Each target seed r uniquely determines the previous compatible
                # seed q. Trace its ancestry until the first repeated seed.
                required = list(caps)
                for r in seeds:
                    q = r
                    for distance in seeds:
                        required[q] = max(required[q],caps[r]-distance)
                        q = (q>>1) | (rule(q)<<(d-1))
                assert online==(1<<m)+sum(v-m for v in required)
                cases += 1
                hidden += online>len(set(lut))
    print('PASS seed-dependent limits',cases,'groups',hidden,'require hidden state')


def examples():
    m,k = 29,22
    for ps in ((2,), (1,2,3,4,5), (1,2,3,4,6,12), tuple(range(1,13)), (11,13)):
        a = phases(ps,m)
        assert phases(ps,157)==a
        cap_room = phases(ps,k)*(1<<(m-k))
        f = cold(ps,(157,)*len(ps),m)
        print('P=' + ','.join(map(str,ps)),
              'K_prefixes',phases(ps,k),'M_prefixes',a,'cold',f,
              'caps padded',m+cap_room//a,'finite',m+(cap_room-f)//a)
    # M=3, p=2,3 and newest bits 010. The length-3 stream reports (3,3).
    # Neither choice of a fourth bit allows (3,3) on a mature stream.
    print('M=3 P=2,3 finite age (3,3) from 010. At W=C=4, 0100 gives (3,4) and 0101 gives (4,3).')


if __name__ == '__main__':
    finite_test()
    nonuniform_test()
    examples()
