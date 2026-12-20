from collections import defaultdict
import sys,csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def report(source,external):
    counts={r['program']:int(r['instructions']) for f in ['e12/branch_reference.csv','e12/branch_holdout.csv','extended/branches.csv'] for r in read(root/f)}
    models=defaultdict(dict)
    for r in read(source):
        k=tuple(int(r[z]) for z in ['w','delay','mode','k','p'])
        assert r['program'] not in models[k]
        models[k][r['program']]=r
    for (w,d,m,k,p),rows in models.items():
        base=models[w,d,0,w-8,1]
        assert rows.keys()==base.keys() and len(rows)==(6 if external else 18)
        if not m:continue
        result=[w,d,m,k,p]
        for field in ['misses','gehl_miss']:
            if w==30 and field=='gehl_miss':
                result+=['']*5;continue
            group={n:(int(r[field])-int(base[n][field])) for n,r in rows.items()}
            delta=[1000*v/(2000000 if external else counts[n]) for n,v in group.items()]
            result+=[sum(group.values()),round(sum(delta)/len(delta),5),sum(v<0 for v in delta),sum(v>0 for v in delta),round((sum(delta)-min(delta))/(len(delta)-1),5)]
        print('cbp' if external else 'rv',*result,sep=',')
if __name__=='__main__':
    print('group,w,delay,mode,k,p,delta,mpki,wins,losses,omit_best,gd,gmpki,gw,gl,gomit_best')
    report(sys.argv[1],False);report(sys.argv[2],True)
