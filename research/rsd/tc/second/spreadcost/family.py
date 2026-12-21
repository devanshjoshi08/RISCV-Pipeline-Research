"""Enumerate eligible seed and capped distance keys at PC=0. Fixed PC adds a common XOR."""
from collections import Counter

def key(v):
    # XOR adjacent differences first. Cyclic wrap adds bit zero at position 31.
    row=(v^(v>>8)^(v>>16)^(v>>24))&255
    diff=v^(v>>1)^((v&1)<<31)
    tag=(diff^(diff>>9)^(diff>>18)^(diff>>27))&511
    return (tag<<8)|row


def enumerate_keys():
    # Enumerate the native image by closing the 32 basis images under XOR.
    native={0}
    for j in range(32):
        column=key(1<<j)
        native.update({v^column for v in native})
    assert len(native)==65536 and all((k>>8).bit_count()%2==0 for k in native)
    words=[s|(s<<12)|((s&255)<<24) for s in range(4096)]
    counts=Counter(map(key,words))
    assert set(counts.values())=={2} and len(counts)==2048
    # Remove the eligible raw words from every fiber before counting overlaps.
    rest={k:(1<<32)//len(native)-counts[k] for k in native}
    assert min(rest.values())==65534 and max(rest.values())==65536
    assert sum(rest.values())==(1<<32)-4096
    arms=['raw','threshold','literal','spread','complete']
    by_mode=[Counter() for _ in arms]
    for s,x in enumerate(words):
        assert x>>12==x&0xfffff
        for d in range(32):
            fixed=x^0x60000000
            literal=fixed^(d<<24)
            spread=literal^(0x84000000 if d&4 else 0)
            full=key(spread)^((s&1)<<8)
            assert ((full>>8).bit_count()&1)==(s&1)
            for counter,k in zip(by_mode,[key(x),key(fixed),key(literal),key(spread),full]):
                counter[k]+=1
    rows=[]
    for mode,seen,mult in zip(arms,by_mode,[64,64,4,2,1]):
        assert set(seen.values())=={mult} and len(seen)*mult==131072
        outside=set(seen)-native
        assert len(outside)==(65536 if mode=='complete' else 0)
        rows.append(dict(design=mode,eligible_keys=len(seen),eligible_pairs_per_key=mult,
            keys_also_used_by_nonmatching=len(seen)-len(outside),keys_exclusive_to_matching=len(outside),
            keys_with_65534_nonmatching_words=sum(rest.get(k,0)==65534 for k in seen),
            keys_with_65536_nonmatching_words=sum(rest.get(k,0)==65536 for k in seen)))
    return rows
