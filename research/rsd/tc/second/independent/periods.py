"""Optional trace replay. Count periodic suffixes of retired outcomes before each PC."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack
import sys
from check import PROGRAMS, verify_refs


def sites(root, p, refs, meta):
    trace = (root/(p+'.trace')).read_bytes()
    assert len(trace) == 24*int(meta['instructions'])
    assert sha256(trace).hexdigest()==meta['trace_sha256']
    prior = n = 0
    expected = 4096
    counts = {pc:Counter() for pc in refs}
    runs = {pc:Counter() for pc in refs}
    for pc,w,nxt,rd,value,flags in iter_unpack('<6I',trace):
        assert pc==expected
        expected=nxt
        if w & 127 != 0x63:
            continue
        total,taken,target,word = refs[pc]
        assert w==word and nxt in (pc+4,target) and flags==1+2*(nxt==target)
        y=int(nxt==target)
        c=counts[pc]
        c['count']+=1
        c['taken']+=y
        if y == (2*taken >= total):
            c['trailing'] += 1
        else:
            runs[pc][c['trailing']] += 1
            c['trailing'] = 0
        matches = (prior>>11)==y
        for width in (32,64):
            if n>=width:
                c['p'+str(width)]+=1
                if n<width+127:
                    c['active'+str(width)]+=1
                    c['break'+str(width)]+=not matches
        n = n+1 if n<12 or matches else 12
        prior=((prior<<1)|y) & 4095
    assert pc==expected==0x1004
    for pc,c in sorted(counts.items()):
        assert (c['count'],c['taken'])==refs[pc][:2]
        assert c['p64']<=c['p32']<=c['count']
        pattern=runs[pc]
        majority=int(2*c['taken']>=c['count'])
        assert sum((k+1)*v for k,v in pattern.items())+c['trailing']==c['count']
        yield dict(program=p,pc=pc,majority=majority,run_lengths=len(pattern),
                   most_common=min(pattern,key=lambda k:(-pattern[k],k)) if pattern else '',
                   frequency=max(pattern.values(),default=0),trailing=c['trailing'],**{k:c[k] for k in
                   'count taken p32 active32 break32 p64 active64 break64'.split()})


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('batch',type=Path,help='Directory with the rebuilt newapps .trace files')
    root=ap.parse_args().batch
    refs,meta=verify_refs()
    rows=[r for p in PROGRAMS for r in sites(root,p,refs[p],meta[p])]
    out=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
