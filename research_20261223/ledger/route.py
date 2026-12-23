"""Steering estimate with shared assumptions from ../literature/steering/nets.py."""
from algebra import footprint,L
import itertools, math, csv,sys
from functools import lru_cache
def steering(n,S):
    # Binary cyclic rotate to a fixed subset of offsets. Discard unused muxes
    # by propagating required outputs backwards across a stage permutation.
    depth=(n-1).bit_length()
    @lru_cache(None)
    def dp(steps):
        j=steps.bit_length()
        if not j:return 0,frozenset(v%n for v in S)
        choices=[]
        for b in range(j):
            if (steps>>b)&1:
                prev,idx=dp(steps^(1<<b))
                choices.append((prev+len(idx),idx|{(i+(1<<b))%n for i in idx}))
        assert all(v[1]==choices[0][1] for v in choices)
        return min(choices,key=lambda v:v[0])
    return dp((1<<depth)-1)[0],depth
def banked(n,offs):
    assert max(offs)<n
    for banks in range(len(offs),n+1):
        if len({x%banks for x in offs})!=len(offs):continue
        rows=math.ceil(n/banks)
        legs,depth=steering(banks,offs)
        yield banks,rows*banks,legs+banks*(rows-1),depth+(rows-1).bit_length()
def compare():
    out=csv.writer(sys.stdout)
    out.writerow('k variant helpers slots bank_count padded_slots padded_bits eligible_differences max_group_read mux2 depth index'.split())
    for k,extra in [(6,0),(7,0),(8,0),(8,6),(8,13),(9,0),(10,2),(16,32)]:
        raw,pre,words=footprint(L,k,128)
        for name,offs,bits,add in [('prefix',pre|{-1},50+extra,0),('taps',raw|{0},5*k,round(50*sum((y-x)*5>48+5*(k-1) for x,y in zip((0,)+L,L))*math.ceil((127+k)/k)))]:
            if name=='taps'and k==8 and extra:continue
            # For anchors this is only a storage comparator. The chosen division
            # by adjacent gaps need not ensure all short raw words are in offs.
            # A finished group g must also recover its own raw word. Read
            # P[g+1] in addition to the aligned older group and its endpoints.
            distinct={x-y for x in offs for y in offs}
            eligible=words-len({d%words for d in distinct})
            anchors_per=add//math.ceil((127+k)/k)
            options=list(banked(words,offs))
            for desc,i in [('small',min(options,key=lambda r:(r[1],r[2]))),('mux',min(options,key=lambda r:(r[2],r[1]))),('few',options[0])]:
                b,cap,mux,depth=i
                out.writerow([k,name,extra if add==0 else '-',words,b,cap,cap*bits+add,eligible,len(offs)*bits+anchors_per,bits*mux+add-anchors_per,depth,desc])
if __name__=='__main__':compare()
