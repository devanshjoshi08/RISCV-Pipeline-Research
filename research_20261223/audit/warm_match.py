"""Pythia event matching by exact demand access identities."""
from collections import Counter
import struct,sys
def compare(a,b):
    return [next((i for i,(x,y) in enumerate(zip(a,b))if x!=y),min(len(a),len(b))),sum(x!=y for x,y in zip(a,b))]
def analyse(p,x,y):
    a,b=[memoryview(data[0]).cast('I') for data in (x,y)]
    print('fetch',p,*compare(a,b),*compare(a[:500408],b[:500408]),a[500407],b[500407],sep=',',file=sys.stderr,flush=True)
    a,b=[list(struct.iter_unpack('<4Q2I4BI',data[1]))for data in (x,y)]
    key=lambda e:(e[0],e[1],e[2],e[6])
    print('random',p,*compare([e[5:6]+e[9:10]for e in a],[e[5:6]+e[9:10]for e in b]),*compare([key(e)for e in a],[key(e)for e in b]),sum(e[9] for e in a),sum(e[9]for e in b),sum(e[9] and key(e)==key(f)for e,f in zip(a,b)),sep=',',file=sys.stderr,flush=True)
    for warm in (1,0):
        for typ in sorted(set(e[6]for e in a+b)):
            win=lambda e:e[6]==typ and e[7]==warm
            A,B=([e for e in stream if win(e)]for stream in [a,b])
            def unique(stream):
                counts=Counter(map(key,stream))
                return {key(e):(j,e)for j,e in enumerate(stream)if counts[key(e)]==1}
            left,right=unique(a),unique(b)
            pairs=[(j,h,e,f)for k,(j,e) in left.items()if win(e)and k in right for h,f in [right[k]]if win(f)]
            count=lambda expr:sum(expr(j,h,e,f)for j,h,e,f in pairs)
            print('class',p,warm,typ,len(A),len(B),sum(e[9]for e in A),sum(e[9]for e in B),sum(key(e)in left for e in A),sum(key(e)in right for e in B),len(pairs),count(lambda j,h,e,f:j!=h),count(lambda j,h,e,f:e[9] or f[9]),count(lambda j,h,e,f:e[9]!=f[9]),count(lambda j,h,e,f:e[4]!=f[4]),count(lambda j,h,e,f:e[3]!=f[3]),sum(e[0]!=0 for e in A),sum(e[2]!=0 for e in A),sep=',',file=sys.stderr,flush=True)
