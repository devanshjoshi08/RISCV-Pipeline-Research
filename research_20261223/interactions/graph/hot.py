#!/usr/bin/env python3
import sys,pathlib,struct,gzip,lzma,collections
R=struct.Struct('<Q8B6Q');base=pathlib.Path(__file__).resolve().parents[2]/'scratch/traces/Graph'
for m in sys.argv[1:]:
    f=next(base.glob(m+'*'));op=lzma.open if f.name.endswith('xzprefix') else gzip.open
    with op(f,'rb') as stream:stream.read(300000*64);data=stream.read(100000*64)
    T=collections.defaultdict(collections.Counter);L=collections.Counter();last={};d=collections.defaultdict(collections.Counter)
    for pc,b,t,*r in R.iter_unpack(data):
        if b:T[pc][t]+=1
        if r[8]:
            L[pc]+=1
            if pc in last:d[pc][r[8]-last[pc]]+=1
            last[pc]=r[8]
    print(f.name)
    print('branches',[(hex(pc),c[0],c[1]) for pc,c in sorted(T.items(),key=lambda x:min(x[1].values()) if len(x[1])==2 else 0,reverse=True)[:6]])
    print('loads',[(hex(pc),n,d[pc].most_common(3)) for pc,n in L.most_common(5)])
    if len(sys.argv)==2:
        for j,(pc,b,t,*r) in enumerate(R.iter_unpack(data[:64*64])):
            print(j,hex(pc),f'B{t}' if b else '--','+'.join(str(v) for v in r[:2] if v),'←','+'.join(str(v) for v in r[2:6] if v),*[('W' if k<2 else 'R')+hex(a) for k,a in enumerate(r[6:]) if a])
