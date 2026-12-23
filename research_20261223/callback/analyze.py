import csv,re
from pathlib import Path
from statistics import median
from collections import defaultdict
D=Path(__file__).resolve().parent
S=D.parent/'scratch/callback'
def main(v):
    print('binary',v)
    data=defaultdict(dict)
    checks=defaultdict(set)
    for r in csv.DictReader((D/f'out{v}.csv').open()):
        s,f,p,k,h,i=map(int,(r[name]for name in 'stride form path kind h rep'.split()))
        x=data[s,h,f,k,p]
        assert i not in x;x[i]=int(r['ns'])/int(r['n'])
        checks[i,h].add((r['start'],r['n'],r['sum']))
    assert len(data)==208 and all(len(x)==17 for x in data.values())
    assert len(checks)==17*8 and all(len(x)==1 for x in checks.values())
    print('stride h ret omit write route skip fill indirect (direct/indexed ns per iteration and pairwise indexed wins)')
    for s,h in sorted(set(k[:2]for k in data)):
        out=[]
        for f in [0,1]:
            for k in range(3):
                a,b=[data[s,h,f,k,i]for i in range(2)]
                out.append('%.2f/%.2f(%d)'%(median(a.values()),median(b.values()),sum(a[i]>b[i] for i in a)))
        print(s,h,'%.2f'%median(data[s,h,2,0,0].values()),*out)
def asm(v):
    src=(S/f'code{v}.s').read_text()
    with (D/f'loops{v}.s').open('w')as f:
        for name in ['pair0','pair1','list0','list1','returned','omit','write','route','skip','fill','indirect','value']:
            body=src.split('\n_'+name+':\n')[1].split('\n_')[0].strip().splitlines()
            if name in ['pair0','pair1','list0','list1','returned']:
                end=next(i for i,line in enumerate(body)if 'b.ne' in line)
                target=int(body[end].split()[-1],16)
                start=next(i for i,line in enumerate(body)if int(line.split()[0],16)==target)
                body=body[start:end+1]
                assert sum('blr' in line for line in body)==1
                if name!='returned':
                    assert any('str\txzr' in line for line in body)
                    assert any('ldr\tx' in line for line in body)
            else:
                body=body[:1+next(i for i,x in enumerate(body)if x.endswith('ret'))] if name not in ['omit','skip'] else body
            print('_'+name+':',*body,sep='\n',file=f)
if __name__=='__main__':
    for v in (0,1):
        main(v)
        if (S/f'code{v}.s').is_file():asm(v)
