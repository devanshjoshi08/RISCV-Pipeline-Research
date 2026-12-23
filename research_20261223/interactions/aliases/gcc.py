#!/usr/bin/env python3
"""Test whether the 0x40f705 self-read in GCC can be treated as a constant."""
from run import cases
import lzma,struct,collections
path=next(p for p,n in cases('spec17') if n=='602.gcc_s-734B')
with lzma.open(path,'rb') as f:data=f.read(1850000*64)
results=[collections.Counter(),collections.Counter()]
previous=None;last=[-1]*256;lastpc=[-1]*256
for n,(pc,b,t,d,s,rd) in enumerate(struct.iter_unpack('<QBB2s4s16xQ24x',data)):
    c=results[int(n>=1000000)]
    if n>=150000 and pc==0x40f705:
        assert set(d)=={9,25} and s==bytes([9,0,0,0])
        c['self']+=1
    if pc==0x40f70a:
        assert set(s)=={0,15,8} and rd
        if n>=150000:
            c['loads']+=1
            if previous and n-previous[0]<=32:
                c['recent']+=1
                c['same_raw']+=max(last[15],last[8])<previous[0]
                c['changed_ea']+=rd!=previous[1]
                if rd!=previous[1] and max(last[15],last[8])<previous[0]:
                    c['contradictions']+=1
                    c['minus_eight']+=rd+8==previous[1]
                    unroll=tuple(x[0] for x in struct.iter_unpack('<Q56x',data[(previous[0]+1)*64:(n+1)*64]))
                    if unroll==(0x40f70f,0x40f714,0x40f719,0x40f700,0x40f703,0x40f705,0x40f708,0x40f70a):
                        assert last[54]==n-1 and last[9]==n-2 and last[55]<previous[0]
                        assert data[(n-1)*64+12:(n-1)*64+16]==bytes([55,0,0,0])
                        c['verified_sequence']+=1
        previous=(n,rd)
    for x in d:
        if x:last[x]=n;lastpc[x]=pc
for w in results:print(dict(w))
