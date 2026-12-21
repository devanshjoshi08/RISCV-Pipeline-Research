"""Identify two COBS tests from ELF, ROM, source, register and packet evidence."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from pathlib import Path
from struct import iter_unpack
import sys
import tarfile
from check import ROOT, verify_refs
from locate import symbols, source_check, inputs

LIMITS=(32,64,159,191)
BINS=('lt32','32_63','64_158','159_190','191plus')


def reference(root):
    source_check(root)
    refs,meta=verify_refs()
    trace,rom=inputs(root,'cobs',meta['cobs'])
    nm=symbols(root,'cobs')
    assert nm['cobs_encode']==(0x1834,0x128,'T')
    assert nm['source']==(0x2ed4,5120,'r')
    data=rom[0x2ed4:0x2ed4+5120]
    assert all(v==((i*823+i//19)%255+1 if i%1024<510 or (i*3+i*i//9)%13>1 else 0)
               for i,v in enumerate(data))
    assert refs['cobs'][6284][2:]==(6352,0x04081263)
    assert refs['cobs'][6364][2:]==(6380,0x01e70863)
    state=[0]*32
    history=visits=0
    events=[]
    for pc,w,nxt,rd,v,flags in iter_unpack('<6I',trace):
        if pc==0x1834:
            assert state[12]==0x2ed4 and state[13]==5120
            search=1
        if pc==6284:
            idx=visits%5120
            assert state[12]==0x2ed4+idx+1 and state[16]==data[idx]
            assert (flags==3)==bool(data[idx])
            search=search+1 if data[idx] else 1
            visits+=1
        if pc==6360:
            assert (flags==3)==(visits%5120==0)
        if pc==6364:
            assert state[14]==search and state[30]==255
            assert (flags==3)==(search==255)
            if search==255:
                search=1
        if flags&1:
            y=flags>>1
            if pc in (6284,6360,6364):
                assert w==refs['cobs'][pc][3] and nxt==(refs['cobs'][pc][2] if y else pc+4)
                d=(history^(history>>12))&((1<<179)-1)
                length=12+(d&-d).bit_length()-1 if d else 191
                events.append((pc,y,BINS[bisect_right(LIMITS,length)],history&0xffffff))
            history=(history<<1|y)&((1<<191)-1)
        if rd:
            state[rd]=v
    assert visits==3*5120 and len(events)==43449
    return events,refs['cobs']


def read(events, refs):
    waiting={f'{mode}_{mask}.log':(mode,mask) for mode in ('local','short') for mask in range(8)}
    output=[]
    with tarfile.open(ROOT/'cobs/events.tar.xz','r|xz') as ar:
        for member in ar:
            assert member.isfile() and member.size<1<<24
            mode,mask=waiting.pop(member.name)
            f=ar.extractfile(member)
            expect=[f'TC_HISTORY W=64 K=56 P=12 enabled={int(mode=="short")}',f'SUBSET {mask}',
                    f'TC_LOCAL cap=63 enabled={int(mode=="local")}', 'TC_SHORT W=32 K=24 P=12 enabled=1']
            assert [f.readline().decode().strip() for _ in expect]==expect
            counts=defaultdict(Counter)
            addresses=Counter()
            bad=Counter()
            for pc,y,span,recent in events:
                tag,k,j,source,guess,actual,h,short,idx,label=f.readline().split()
                start=2*int(k,16)
                offset=int(j)
                assert tag==b'TRAIN' and (start&~15)+2*offset-2==pc and int(actual)==y
                assert start<=pc and guess in (b'0',b'1') and 0<=int(source)<=5
                addresses[pc,start,offset]+=1
                wrong=int(guess)!=y
                bad[pc]+=wrong
                row=counts[pc,start,offset,span,y]
                row['n']+=1
                row['wrong']+=wrong
                row['recent_diff']+=(int(h,16)&0xffffff)!=recent
                row['projected_diff']+=(int(h,16)&0xffffffff)!=int(short,16)
                row['bank32']+=int(source)==4
                row['wrong_bank32']+=int(source)==4 and wrong
            assert addresses=={(6284,6272,7):15360,(6360,6352,5):14046,
                               (6364,6352,7):1,(6364,6364,7):14042}
            assert f.readline().startswith(b'TC_CHECK ')
            log=f.read().splitlines()
            assert log[-1].startswith(b'OBS ')
            scores={}
            for line in log[:-1]:
                tag,pc,n,t,e,target=line.split()
                assert tag==b'SITE' and (int(n),int(t))==refs[int(pc)][:2]
                scores[int(pc)]=int(e)
            assert scores.keys()==refs.keys() and all(scores[p]==bad[p] for p in (6284,6360,6364))
            for (pc,start,offset,span,y),row in counts.items():
                output.append(dict(mode=mode,mask=mask,pc=pc,packet_byte=start,halfword_offset=offset,
                                   prior_period_length=span,actual=y,**row))
    assert not waiting
    return sorted(output,key=lambda r:(r['mode'],r['mask'],r['pc'],r['packet_byte'],
                                       BINS.index(r['prior_period_length']),r['actual']))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path,help='Rebuilt newapps scratch containing batch, src and work')
    rows=read(*reference(ap.parse_args().root))
    w=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
