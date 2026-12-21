"""Small independent checks for horizon.md. Uses only Python's standard library."""
from itertools import product

MASK=(1<<64)-1
TEST56=(1<<56)-(1<<12)

def column(j):
    # Row in bits 0..7, tag in 8..16. Position zero wraps to position 63.
    return (1<<(j%8)) ^ (1<<(8+j%9)) ^ (1<<(8+((j-1)%64)%9))

def key(h):
    z=0
    while h:
        k=h & -h
        z ^= column(k.bit_length()-1)
        h ^= k
    return z

def diff(t):
    return (0xff | (0xff<<9))<<t

def check_wires():
    # Changes to the key for the two pairs with coinciding successors.
    assert column(56)==(1 | (1<<9) | (1<<10))
    assert column(63)==(128 | (1<<8) | (1<<16))
    assert column(56)&column(63)==0

def check_upper():
    sums={0}
    for j in range(48,64):
        sums |= {v^column(j) for v in sums}
    assert len(sums)==65536
    for t in range(1,48):
        assert key(diff(t))==0
        assert diff(t)<1<<64 and diff(t)>>(t-1)==diff(1)
        if t<47:
            assert (diff(t+1)>>1 ^ diff(t)) & ((1<<55)-1)==0
    # A present difference at input position zero cannot masquerade as
    # the shifted nullword with changes confined to positions 55..63.
    assert key(diff(0))==(1<<8)^(1<<16)
    assert all(key(diff(0)^(v<<55)) for v in range(1<<9))

def pair(a,b,inputs,offset,allow_marker):
    for t in range(len(inputs)+1):
        for h in (a,b):
            # Either literal, or the length-56 marker equals the raw top bit.
            if (h ^ (h<<12)) & TEST56 == 0:
                assert t==55 and allow_marker and h==a
                assert (h>>56 ^ h>>44)&1 and (h>>63 ^ h>>3)&1
        assert (a^b)==(offset<<t)
        if t<len(inputs):
            a=((a<<1)|inputs[t])&MASK
            b=((b<<1)|inputs[t])&MASK

def check_lower():
    assert all(key(257<<t)&255==0 for t in range(56))
    # Vary all twelve starting symbols. Test periodic and broken continuations.
    cases=0
    for block in product((0,1),repeat=12):
        for broken in (0,1):
            u=list((block*5)[:55])
            u[51]^=broken
            a=u[11] | ((1-u[10])<<1) | ((1-u[51])<<8) | (u[10]<<13)
            pair(a,a^257,u,257,True)
            a=(1-u[11]) | (1<<21)
            pair(a,a^diff(1),u[:46],diff(1),False)
            cases+=1
    return cases

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Python assertions are required')
    check_wires()
    check_upper()
    n=check_lower()
    print('PASS rank 16, 47 translated differences, 512 wrap corrections')
    print('PASS row and key lower witnesses per interface',n)
