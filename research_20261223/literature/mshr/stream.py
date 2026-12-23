#!/usr/bin/env python3
"""Audit same-PC strides in the high-gain graph prefix."""
import collections, lzma, pathlib, struct
p=next((pathlib.Path(__file__).resolve().parents[2]/'scratch'/'traces'/'Graph').glob('*PageRank.com*xzprefix'))
with lzma.open(p,'rb') as f:
    f.read(300000*64)
    buf=f.read(600000*64)
ins=list(struct.iter_unpack('<Q8B6Q',buf))
print(len(ins),'instructions')
print('PC counts',[(hex(k),v) for k,v in collections.Counter(x[0] for x in ins).most_common(10)])
for field in [9,11]:
    t=[x for x in ins if x[field]];z=[x[field] for x in t]
    print('store' if field==9 else 'load',len(t),'unique PCs',len(set(x[0] for x in t)),'addresses',len(set(z)),'lines',len(set(a>>6 for a in z)))
    for pc,n in collections.Counter(x[0] for x in t).most_common(5):
        q=[x[field] for x in t if x[0]==pc]
        print(hex(pc),n,hex(min(q)),hex(max(q)),collections.Counter(a-b for a,b in zip(q[1:],q)).most_common(3))
