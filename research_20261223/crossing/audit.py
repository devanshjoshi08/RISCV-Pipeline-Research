"""Read linked code, compare instruction sequences against ID labels from CSV."""
from collections import defaultdict
from pathlib import Path
from statistics import median
import csv,re
D=Path(__file__).resolve().parent
S=D.parent/'scratch/crossing'
def check(name,seed):
    isgap=name=='distance'
    txt=(S/(('distance'if isgap else 'encoding')+str(seed))/('text.txt' if isgap else 'asm.txt')).read_text()
    code={int(n):body for n,body in re.findall(r'^_a([0-9]+):\n(.*?\tret\b)',txt,flags=re.S|re.M)}
    assert len(code)==(224 if isgap else 128)
    groups=defaultdict(set); times=defaultdict(list)
    bykey={}
    with (D/f'{name}{seed}.csv').open()as f:
        for r in csv.DictReader(f):
            j=int(r['index']);d=int(r['delay'])
            if isgap:p,g,o,l,b=[int(r['pad']),int(r['gap']),0,0,0]
            else:
                o,l,b,c=map(int,[r[k] for k in ('old','load','base','place')]);p=0;g=0 if c else 7+2*d
            key=(d,p,g,o,l,b)
            assert key==bykey.setdefault(j,key)
            times[(d,int(r['hits']),g==0,j)].append(int(r['ns'])/int(r['n']))
    assert set(bykey)==set(code)and len(set(bykey.values()))==len(code)
    for j,body in code.items():
        d,p,g,o,l,b=bykey[j]
        seq=[(int(line[:16],16),''.join(line[16:].split())) for line in body.splitlines()]
        start=seq[0][0];assert start%256==0
        assert all(pc==start+4*i for i,(pc,_)in enumerate(seq))
        ins=[x for _,x in seq]
        assert ins[:2]==['movw8,#0x352d','movkw8,#0x7feb,lsl#16']
        assert ins[2:8+p]==['nop']*(6+p)
        lp=ins[8+p:]
        assert lp[-3]=='b.ne'+hex(start+32+4*p)
        old=['strx3,[x%d]'%b,'strx3,[x%d,xzr]'%b,'strx3,[x%d,x7]'%b,'sturx3,[x%d]'%b][o]
        load=['ldrx3,[x0]','ldrx3,[x0,xzr]','ldrx3,[x0,x7]','ldurx3,[x0]'][l]
        assert lp.index('strx12,[x11]')-lp.index(old)==1+g
        assert lp[-5]==load,(j,lp[-5],load)
        lp[-5]='LOAD';lp.remove(old)
        assert lp.count('mulw11,w11,w8')==d
        groups[d,p].add(tuple(lp[:-3]))
    assert all(len(s)==1 for s in groups.values())
    print(name,seed,len(code),'loops with verified S0/S1 gap, encoding, loop entry and branch, and identical other operations')
    if not isgap:
        print('d h median across 32 forms, ns per iteration, early adjacent')
        for d,h in sorted({k[:2] for k in times}):
            print(d,h,*['%.3f'%median(median(v)for k,v in times.items() if k[:3]==(d,h,a))for a in [False,True]])
if __name__=='__main__':
    for s in (137,223):check('distance',s)
    for s in (17,71):check('address',s)
