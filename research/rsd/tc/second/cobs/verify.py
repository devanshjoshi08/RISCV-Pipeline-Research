"""Recompute the 32-bit training views, tags, indices and endpoints independently."""
import csv,tarfile,sys
from functools import lru_cache
from collections import Counter
from pathlib import Path
here=Path(__file__).resolve().parent
assert __debug__
@lru_cache(None)
def projected(h,local):
    n=next((j for j in range(12,63) if (h>>(j-12)^h>>j)&1),63)
    if not local and n>=56 and not ((h>>63^h>>3)&1):
        pattern=sum((h>>(i%12)&1)<<(i-56) for i in range(56,63))
        n=191-((h>>56&127)^pattern)
    raw=h&0xffffffff
    if n>=32:return raw^(max(159-n,0)<<24)
    if n>=24:return (raw&0x7fffffff)|((1-(h>>7&1))<<31)
    return raw
@lru_cache(None)
def fold(addr,view):
    ix=(addr^(addr>>8)^(addr>>16))&255
    tag=addr&511
    for j in range(32):
        ix^=((view>>j)&1)<<(j%8)
        tag^=((view>>j ^ view>>((j+1)%32))&1)<<(j%9)
    return ix,tag
def read():
    ref={}
    with tarfile.open(here.parent/'validation/sim.tar.xz','r|xz') as ar:
        for f in ar:
            if f.name.startswith('cobs_'):
                ref[f.name[5:-4]]=ar.extractfile(f).read().split(b'TC_CHECK ')[1]
    expected={f'{v}_{i}.log' for v in ('local','short') for i in range(8)}
    lookup={('local',0):'raw',('short',0):'long',('short',7):'joint',('local',7):'projection'}
    with tarfile.open(here/'events.tar.xz','r|xz') as ar:
        for f in ar:
            expected.remove(f.name)
            v,i=f.name[:-4].split('_')
            mask=int(i)
            pre,post=ar.extractfile(f).read().split(b'TC_CHECK ')
            if (v,mask) in lookup:assert post==ref[lookup[v,mask]]
            head,*body=pre.splitlines()
            assert head.decode()==f'TC_HISTORY W=64 K=56 P=12 enabled={int(v=="short")}'
            assert [s.decode() for s in body[:3]]==[f'SUBSET {mask}',f'TC_LOCAL cap=63 enabled={int(v=="local")}','TC_SHORT W=32 K=24 P=12 enabled=1']
            groups={pc:Counter() for pc in [6284,6360,6364]}
            for line in body[3:]:
                tag,a,off,k,pred,act,h,w,idx,stored=line.split()
                assert tag==b'TRAIN'
                a,h,w,idx,stored=(int(x,16) for x in [a,h,w,idx,stored])
                pc=((a&~7)+int(off))*2-2
                stat=groups[pc]
                assert (a>>3)==pc>>4 and int(k) in range(6)
                en=mask&(1 if pc==6284 else 2)
                assert w==(projected(h,v=='local') if en else (h&0xffffffff))
                assert fold(a,w)==(idx,stored)
                stat['total']+=1
                stat['taken']+=int(act)
                stat['changed']+=w!=(h&0xffffffff)
                stat['wrong']+=pred!=act
                stat['false_positive']+=pred==b'1' and act==b'0'
                stat['provider']+=k==b'4'
            rows=post.decode().splitlines()
            counts={int(z[1]):tuple(map(int,z[2:5])) for z in (l.split() for l in rows[1:-1])}
            obs={k:int(n) for k,n in [word.split('=') for word in rows[-1].split()[1:]]}
            assert rows[0]=='retired={retired} cond={cond} errors={errors} done=1'.format(**obs)
            assert obs['count']==obs['retired']==379500 and obs['cond']==128548
            assert (sum(x[2] for x in counts.values())==obs['errors'])
            for pc,g in groups.items():
                assert counts[pc]==(g['total'],g['taken'],g['wrong'])
                yield dict(view=v,mask=mask,cycles=obs['cycles'],errors=obs['errors'],pc=pc,**g)
    assert not expected
if __name__=='__main__':
    rows=list(read())
    w=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
