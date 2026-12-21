"""Cross-check assignment differences over the full 12+5 feature family."""
from collections import Counter


def key(v):
    row=(v^(v>>8)^(v>>16)^(v>>24))&255
    diff=v^(v>>1)^((v&1)<<31)
    tag=(diff^(diff>>9)^(diff>>18)^(diff>>27))&511
    return (tag<<8)|row


def enumerate_keys():
    # At any common PC the same XOR is applied to every key.
    native={0}
    for j in range(32):
        column=key(1<<j)
        native.update({v^column for v in native})
    assert len(native)==65536 and all((k>>8).bit_count()%2==0 for k in native)
    # A native key has 65,536 low-word preimages. Removing all 4,096
    # matching low words still leaves at least one nonmatching preimage.
    seen=[Counter() for _ in range(3)]
    classes=Counter()
    for s in range(4096):
        for d in range(32):
            w=s|(s<<12)|(((s&255)^96^d)<<24)
            literal=key(w)
            complete=key(w^(0x84000000 if d&4 else 0))^((s&1)<<8)
            pair=literal^((s&1)<<8)^((d&4)<<7)
            assert (pair&255)==(literal&255)
            assert (pair!=literal)==(complete!=literal)==bool((s&1)|(d&4))
            assert (complete^pair)==(0x19a84 if d&4 else 0)
            assert (pair in native)==((s&1)==((d>>2)&1))
            assert (complete in native)==(s&1==0)
            classes[s&1,(d>>2)&1,((pair^literal)>>8),int(complete in native),int(pair in native)]+=1
            for counter,k in zip(seen,[literal,complete,pair]): counter[k]+=1
    assert set(seen[0].values())=={4} and len(seen[0])==32768
    assert all(len(c)==131072 and set(c.values())=={1} for c in seen[1:])
    assert len(classes)==4 and set(classes.values())=={32768}
    return [dict(seed0=s,distance2=d,tag_delta_from_literal=t,
                 complete_overlaps_nonmatching=a,pair_overlaps_nonmatching=b,pairs=n)
            for (s,d,t,a,b),n in sorted(classes.items())]
