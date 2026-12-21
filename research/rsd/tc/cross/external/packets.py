"""Post-hoc packet examples. An update is not necessarily a retired-site vote."""
import argparse
from collections import Counter
from pathlib import Path
import struct

from verify import (HERE, MANIFEST, ENTRY, VOTE, REF, files, verify, phase_table,
                    csv_data, digest)

def runs(direction,stream):
    n=0
    counts=Counter()
    for bit in stream:
        if bit==direction:
            n+=1
        else:
            counts[n]+=1
            n=0
    if not counts:
        return '',0,n
    mode=max(counts,key=lambda x:(counts[x],-x))
    return mode,counts[mode],n

def evidence(batch):
    logs=verify()
    phases=phase_table()
    votes={}
    for (p,m),data in files(None,'long',False,None):
        if m!='repeat':
            continue
        c=Counter()
        for line in data.decode('ascii').splitlines():
            match=VOTE.fullmatch(line)
            if match:
                packet=2*int(match[1],16)
                c[packet,match[3]==match[4]]+=1
        for good,k in [(True,'override_correct'),(False,'override_wrong')]:
            assert sum(n for (_,g),n in c.items() if g==good)==logs[p,m][0][k]
        votes[p]=c
    for p in ENTRY:
        trace=(batch/(p+'.trace')).read_bytes()
        assert digest(trace)==MANIFEST[p]['trace_sha256']
        best=set()
        for good in (True,False):
            counts={addr:n for (addr,ok),n in votes[p].items() if good==ok}
            if counts:
                best.update(addr for addr,n in counts.items() if n==max(counts.values()))
        for addr in sorted(best):
            candidates=[pc for pc in REF[p] if addr<=pc<=(addr|15)]
            assert candidates
            for pc in candidates:
                needle=struct.pack('<I',pc)
                seq=bytearray()
                pos=-1
                while True:
                    pos=trace.find(needle,pos+1)
                    if pos<0:
                        break
                    if pos%24==0:
                        _,w,_,_,_,flags=struct.unpack_from('<6I',trace,pos)
                        assert w==REF[p][pc][2] and flags in (1,3)
                        seq.append(flags>>1)
                assert (len(seq),sum(seq))==REF[p][pc][:2]
                t,tn,trailing_t=runs(1,seq)
                n,nt,trailing_n=runs(0,seq)
                yield dict(program=p,packet_byte=addr,changed_to_correct=votes[p][addr,True],
                    changed_to_wrong=votes[p][addr,False],candidate_count=len(candidates),
                    pc=pc,symbol=phases[p][pc][0],count=len(seq),taken=sum(seq),
                    modal_T_before_N=t,T_run_count=tn,trailing_T=trailing_t,
                    modal_N_before_T=n,N_run_count=nt,trailing_N=trailing_n,
                    **{mode+'_errors':logs[p,mode][1][pc][0] for mode in ('raw','exit','repeat','older')},
                    direction_bytes_sha256=digest(seq))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('batch',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=csv_data(list(evidence(args.batch)))
    path=HERE/'packets.csv'
    if args.write:
        path.write_bytes(data)
    else:
        assert path.read_bytes()==data
    print('Verified',data.count(b'\n')-1,'candidate packet/site associations')
