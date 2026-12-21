"""Fixed-PC linear maps from the published software. PC cancels in XORs."""
def compact(k, x, t=8, n=30):
    x &= (1<<n)-1
    m = (1<<k)-1
    r = (1<<t)-1
    w = k+t
    a = x ^ (x>>w) ^ (x>>(2*w))
    hi = (a>>k)&r
    idx = (a ^ hi ^ (hi>>k)) & m
    tag = (hi ^ ((idx<<1) | (idx>>(k-1)))) & r
    return idx | (tag<<k)


def gehl(x,i=0):
    x &= (1<<(40,24,10)[i])-1
    return (x^(x>>(8-i))^(x>>(16-2*i))^(x>>(24-3*i))
            ^(x>>(32-3*i))^(x>>(40-4*i))) & (1023 if i==0 else 511)


def rank(columns):
    pivots={}
    witness=None
    for j,v in enumerate(columns):
        mask=1<<j
        while v:
            k=v.bit_length()-1
            if k not in pivots:
                pivots[k]=v,mask
                break
            a,b=pivots[k]
            v^=a
            mask^=b
        if not v and witness is None:witness=mask
    return len(pivots),witness


def check(name,w,last,combined):
    k=w-8
    assert rank(last(1<<i) for i in range(k,w))[0]==8
    for p in (2,12):
        def code(v):
            return sum(1<<j for j in range(w) if v>>(j%p)&1)^((v>>p)<<k)
        def info(fn,bits):
            return rank(fn(code(1<<j)) for j in bits)
        age=info(last,range(p,p+7))[0]
        same_age=info(last,range(p))[0]
        r,alias=info(last,range(p+7))
        s,_=info(combined,range(p+7))
        assert age==7
        example='none'
        if alias is not None:
            assert code(alias) and last(code(alias))==last(0)
            example=f'{code(alias):#x}'
        print(name,p,1<<(p+7),1<<r,1<<(p+7-r),1<<same_age,1<<s,example)


print('family period full_states long_keys multiplicity fixed_age_long_keys joint_keys aliases_zero')
for k in (6,7,8):
    check(f'compact-{k}',30,lambda x:compact(k,x),
          lambda x:compact(k,x) | (compact(k,x,7,12)<<16) |
                   (compact(k,x,6,5)<<32) | (compact(k,x,6,2)<<48))
check('cbp',40,gehl,lambda x:gehl(x)|(gehl(x,1)<<10)|(gehl(x,2)<<19))
