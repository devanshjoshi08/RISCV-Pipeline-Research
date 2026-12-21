"""Offline retired-outcome contexts for the supplemental cohort only. Rebuild traces first."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack
import sys

from blind import HERE, references, read
from locate import symbols

KERNEL={
    'fannkuch':['fannkuch'],
    'sieve':['source_main'],
    'sqlend':['sqlite3_complete'],
    'fix16':['fix16_mul','fix16_div'],
    'tlsf':['tlsf_create_with_pool','tlsf_malloc','tlsf_free','tlsf_realloc',
            'tlsf_block_size','tlsf_get_pool','tlsf_check','tlsf_check_pool'],
    'fastlz':['fastlz_compress_level','fastlz_decompress'],
    'optparse':['optparse_init','optparse_long','optparse_arg'],
    'rectpack':['stbrp_init_target','stbrp_pack_rects']
}


def scan(batch,p,ref,manifest):
    trace=(batch/(p+'.trace')).read_bytes()
    assert sha256(trace).hexdigest()==manifest['trace_sha256']
    assert len(trace)==24*int(manifest['instructions'])
    visits={pc:Counter() for pc in ref}
    contexts=defaultdict(Counter)
    syms=symbols(batch.parent,p)
    entries={syms[f][0] for f in KERNEL[p]}
    ra=end=0
    h=0
    seen=0
    expect=4096
    for pc,w,nxt,rd,value,flags in iter_unpack('<6I',trace):
        assert pc==expect
        expect=nxt
        if pc==end:
            end=0
        if pc in entries and not end:
            end=ra
            assert end
        if rd==1:
            ra=value
        if (w&127)!=99:
            continue
        y=int(nxt!=pc+4)
        assert flags==1+2*y and ref[pc][3]==w and nxt==(ref[pc][2] if y else pc+4)
        v=visits[pc]
        v['n']+=1
        v['kernel']+=int(bool(end))
        v['taken']+=y
        # Retired conditional outcomes only. No prehistory before branch zero.
        if seen>=32 and not ((h^(h>>12))&((1<<20)-1)):
            diff=(h^(h>>12))&((1<<51)-1)
            n=min(seen,12+(diff&-diff).bit_length()-1 if diff else 63)
            assert 32<=n<=63
            v['period32']+=1
            v['kernel32']+=int(bool(end))
            v['kernel63']+=int(bool(end) and n==63)
            v['period33']+=n>=33
            v['cap63']+=n==63
            contexts[pc,h&0xffffffff][n]+=1
        seen+=1
        h=((h<<1)|y)&((1<<63)-1)
    assert pc==expect==0x1004
    for (pc,suffix),freq in contexts.items():
        # All occurrences in a group agree in their unmodified 32-bit suffix.
        v=visits[pc]
        v['suffixes']+=1
        if len(freq)>1:
            v['multi_age']+=sum(freq.values())
        if len({min(8,(n-29)//4) for n in freq})>1:
            v['multi_bin']+=sum(freq.values())
    for pc,v in sorted(visits.items()):
        assert (v['n'],v['taken'])==ref[pc][:2]
        assert v['multi_bin']<=v['multi_age']<=v['period32']<=v['n']
        names=sorted(name for name,(start,size,t) in syms.items() if start<=pc<start+size and t in 'TtWw')
        yield dict(program=p,pc=pc,function='|'.join(names),**{k:v[k] for k in
                   'n taken kernel period32 period33 cap63 kernel32 kernel63 suffixes multi_age multi_bin'.split()})


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('batch',type=Path,help='Directory containing rebuilt finalapps traces')
    batch=ap.parse_args().batch
    meta,refs=references(HERE.parent/'finalapps')
    rows=[r for p in meta for r in scan(batch,p,refs[p],meta[p])]
    for totals in read(HERE.parent/'finalapps/audit.csv'):
        assert int(totals['kernel_cond'])==sum(r['kernel'] for r in rows if totals['program']==r['program'])
    writer=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
