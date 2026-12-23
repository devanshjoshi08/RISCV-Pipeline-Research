import csv
from pathlib import Path
from collections import defaultdict
from statistics import median,quantiles
D=Path(__file__).resolve().parent
def evaluate():
    cells=defaultdict(dict);refs=defaultdict(set)
    for v in range(2):
        for r in csv.DictReader((D/f'history{v}.csv').open()):
            f,p,pre,h,n,i=map(int,(r[name]for name in 'form path pre h n rep'.split()))
            key=(f,p,h,n,pre)
            assert (v,i) not in cells[key]
            cells[key][v,i]=int(r['ns'])/n
            refs[v,i,h,n].add((r['start'],r['sum']))
    assert len(refs)==2*25*3*3 and all(len(x)==1 for x in refs.values())
    assert len(cells)==4*4*3*3 and all(len(x)==50 for x in cells.values())
    print('form path h n, ns per call median(q25,q75) in order same,always write,always omit,route elsewhere')
    for key in sorted(set(k[:-1]for k in cells)):
        out=[]
        for j in range(4):
            vals=cells[(*key,j)].values()
            q=quantiles(vals,n=4)
            out.append('%.2f(%.2f,%.2f)'%(q[1],q[0],q[2]))
        print(*key,*out)
if __name__=='__main__':evaluate()
