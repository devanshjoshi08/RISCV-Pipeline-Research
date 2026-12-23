from pathlib import Path
from statistics import mean,stdev
from collections import defaultdict
import csv,math,random
D=Path(__file__).resolve().parent
def run(label):
    by=defaultdict(dict)
    for r in csv.DictReader((D/f'{label}.csv').open()):
        pol=int(r['policy']);key=(int(r['lane']),int(r['t']))
        assert pol not in by[key]
        by[key][pol]=r
    assert all(len(v)==3 and len({a['weight']for a in v.values()})==1 for v in by.values())
    def calc(r):
        return [float(r[k])for k in ('hamming','ind','joint','bc')]
    rows=[(i,float(v[0]['weight']),*map(calc,(v[0],v[1],v[2]))) for (i,t),v in by.items()]
    n=sum(x[1]for x in rows)
    avg=lambda i,j:sum(x[1]*x[2+i][j] for x in rows)/n
    grouped=[]
    for i in range(32):
        s=w=0
        for t in rows:
            if t[0]==i:s+=t[1]*(t[3][2]-t[2][2]);w+=t[1]
        grouped.append((s,w))
    assert all(a[1]>0 for a in grouped)
    rng=random.Random(90371)
    delta=[]
    for _ in range(3000):
        x=rng.choices(grouped,k=32)
        delta.append(sum(v[0]for v in x)/sum(v[1]for v in x))
    delta.sort()
    print(label,len(by),round(n/(31*32),5),*[' '.join('%.4f'%avg(i,j) for j in range(4))for i in range(3)],'Δ%.4f [%.4f,%.4f]'%(avg(1,2)-avg(0,2),delta[74],delta[2924]),sum(s>0 for s,w in grouped))
if __name__=='__main__':
    print('case nonzero reject | global(changed,ind,joint,BC) | tree(same 4) | previous(same 4) | paired overlap increase [cluster bootstrap] positive lanes')
    for f in ['r6a','r6b','r8a','r4a','r6t','r8t']:run(f)
