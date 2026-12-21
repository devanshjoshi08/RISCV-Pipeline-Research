"""Compare logged training packets in event order and reconstruct the longest-bank key."""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import csv,sys,tarfile
assert __debug__
@lru_cache(None)
def key(addr,h):
    row=(addr^addr>>8^addr>>16)&255
    tag=addr&511
    for j in range(64):
        row^=(h>>j&1)<<(j%8)
        tag^=((h>>j^h>>((j+1)%64))&1)<<(j%9)
    return row,tag
def record(line):
    _,addr,off,b,p,a,h,view,i,t=line.split()
    addr=int(addr,16)
    return 2*((addr&~7)+int(off))-2,addr,int(b),int(p),int(a),int(h,16),view,i,t
def scan():
    obs={}
    with tarfile.open(Path(__file__).with_name('events.tar.xz'),'r|xz') as ar:
        for f in ar:
            name=f.name[:-4]
            if name[-1] in '01':
                obs[name]=[record(line) for line in ar.extractfile(f) if line.startswith(b'TRAIN ')]
    for v in ['local','short']:
        prev=obs[v+'_0']
        now=obs[v+'_1']
        assert len(prev)==len(now)==43449
        changes=Counter()
        for x,y in zip(prev,now):
            assert x[:2]==y[:2] and x[4:6]==y[4:6]
            if x[0]!=6284:assert x[6:]==y[6:]
            if x[0]==6364 and x[3]!=y[3]:
                assert x[3]==1 and y[3]==x[4]==0 and x[2]==5 and y[2]==(2 if v=='short' else 0)
                changes[key(x[1],x[5])]+=1
        n=119 if v=='short' else 117
        assert changes=={(204,213):n}
        for site in [6284,6360,6364]:
            for mask,entries in enumerate((prev,now)):
                both=[e for e in entries if e[0]==site and key(e[1],e[5])==(204,213)]
                assert all(e[4]==(site==6284) for e in both)
                yield dict(view=v,mask=mask,site=site,key_hits=len(both),taken=sum(e[4] for e in both),
                           bank64_provider=sum(e[2]==5 for e in both),errors=sum(e[3]!=e[4] for e in both),
                           flips_at_site=sum(x[3]!=y[3] for x,y in zip(prev,now) if x[0]==site) if mask else 0)
rows=list(scan())
w=csv.DictWriter(sys.stdout,list(rows[0]),lineterminator='\n')
w.writeheader()
w.writerows(rows)
