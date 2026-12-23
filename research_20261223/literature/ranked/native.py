"""Enumerate small ticket permutations and stress full 193-bit arithmetic."""
import ctypes as c
from chain import *
D=c.CDLL('../.work/rank_native.dylib')
D.setup.argtypes=[c.c_int,c.c_int]+[c.c_void_p]*3
D.setup.restype=None
D.go.argtypes=[c.c_int]+[c.c_void_p]*4
D.go.restype=c.c_int
U=c.c_uint32*8
I=c.c_int32*8
R=c.c_uint32*7
P=(0,1,62,63,64,65,126,127,128,129,1023,1024,1983,1984,2046,2047)

def pack(v):
    a=tuple(i for row in v for i in row)
    return (c.c_uint32*len(a))(*a)

def unpack(q,x,r):
    result=[]
    for law,i in reversed(tuple(zip(q,x))):
        r,a=divmod(r,law[i])
        result.append(a)
    assert r==0
    return U(*reversed(result))

def install(rng,q,p,salt):
    assert len(q)==len(p)==8
    where=tuple(tuple(sorted(rng.sample(P,len(a)))) for a in q)
    offset=pack(where)
    D.setup(0,len(q[0]),offset,pack(q),pack(p))
    D.setup(1,len(q[0]),offset,pack(p),pack(q))
    reverse=[]
    for a,b,s in zip(q,p,salt):
        d=sum(max(0,i-j)for i,j in zip(a,b))
        reverse.append((-s)%d if d else 0)
    masks=[U(*(s<<8 for s in v))for v in (salt,reverse)]
    def apply(side,x,r):
        law=p if side else q
        ids=I(*(row[i]for row,i in zip(where,x)))
        rank=unpack(law,x,r)
        z=R()
        ticks=D.go(side,ids,rank,masks[side],z)
        assert 1<=ticks<=57,ticks
        y=tuple(row.index(i)for row,i in zip(where,ids))
        v=sum(int(d)<<(j*32) for j,d in enumerate(z))
        return (y,v),ticks
    return apply

def mass(q,x):
    return prod(law[i]for law,i in zip(q,x))

def stress(rng,kind,cases):
    tickets=high=diag=off=0
    T=1<<24
    for case in range(cases):
        def small():
            if kind=='binary':
                return binary(tuple(rng.randrange(3) for _ in range(8)),2)
            if kind=='ternary':
                return tuple(tuple(rng.choice([(2,1,0),(1,2,0),(0,1,2),(1,1,1),(2,0,1)]))
                             if j<5 else (1,0,0) for j in range(8))
            if kind=='hetero':
                return tuple((k,cap-k)for cap in (2,3,2,5,3,2,1,1)
                             for k in [rng.randrange(cap+1)])
            def law():
                a=[0,T]
                for _ in range(3):
                    a.append(rng.choice((0,1,T-1,T,1<<12,1<<15,1<<20,rng.randrange(T+1))))
                a.sort()
                return tuple(v-u for u,v in zip(a,a[1:]))
            return tuple(law() for _ in range(8))
        q,p=small(),small()
        if kind=='wide' and case<3:
            q=((T,0,0,0),)*8
            p=(((T,0,0,0),)*8,((0,0,0,T),)*8,((T-1,0,1,0),)*8)[case]
        salt=tuple(rng.randrange(T)for _ in range(8))
        call=install(rng,q,p,salt)
        if kind=='wide':
            def points():
                xs=[tuple(max(range(len(a)),key=a.__getitem__)for a in q)]
                xs.extend([tuple(rng.choice([j for j,z in enumerate(a)if z])for a in q)for _ in range(4)])
                for x in xs:
                    f,g=mass(q,x),mass(p,x)
                    for k in sorted(set([0,1,f-1,f//2,g-1,g,g+1,rng.randrange(f)])):
                        if 0<=k<f:yield (x,k),None
            seq=points()
        else:
            seq=perm(q,p,salt).items()
            traversal=ticks(q,p,salt)
        for (x,u),expected in seq:
            (y,v),a=call(0,x,u)
            assert expected is None or expected==(y,v),(x,u,y,v,expected)
            if expected is not None:assert a==traversal[x,u]
            assert (y==x)==(u<mass(p,x)) and v<mass(p,y)
            assert v==u if y==x else v>=mass(q,y)
            back,b=call(1,y,v)
            assert back==(x,u),(q,p,x,u,y,v,back)
            high=max(high,a,b)
            diag+=x==y
            off+=x!=y
            tickets+=1
        perm.cache_clear();ticks.cache_clear();label_pairs.cache_clear();pool.cache_clear();size.cache_clear()
    print(kind,cases,tickets,diag,off,high,sep=',',flush=True)

print('kind,model_pairs,tickets,diagonal,offdiagonal,max_ticks')
r=Random(190099122)
for kind,n in [('binary',24),('ternary',12),('hetero',12),('wide',512)]:
    stress(r,kind,n)
