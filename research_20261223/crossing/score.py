import csv,sys,statistics as st
from collections import defaultdict
from pathlib import Path
D=Path(__file__).resolve().parent
def load(tag):
    data=defaultdict(dict);check=defaultdict(set);steps=set()
    for r in csv.DictReader((D/(tag+'.csv')).open()):
        rep,layout,old,load,hits,off,n,start,count,final,ns=[int(r[k])for k in 'rep layout old load hits offset n initial aliases final ns'.split()]
        assert not off or hits==64
        check[rep,hits].add((n,start,count,final))
        key=(layout,hits,off,old,load)
        assert rep not in data[key]and ns>0
        data[key][rep]=ns/n;steps.add(rep)
    assert len(data)==640 and all(len(d)==len(steps)for d in data.values())
    assert all(len(v)==1 for v in check.values())
    return data
def show(data):
    for l in [0,1]:
        for h,z in [(0,0),(32,0),(63,0),(64,0),(64,2)]:
            print('layout',l,'overlap',h,'offset',z,'median time, old rows load columns')
            v=lambda i,j:data[l,h,z,i,j]
            for i in range(8):
                print(i,*['%.2f'%st.median(v(i,j).values())for j in range(8)])
            for r in [0,7]:
                ratio=[x/v(r,7)[k]for k,x in v(r,0).items()]
                print('paired',r,*[round(a,3)for a in st.quantiles(ratio,n=4,method='inclusive')])
if __name__=='__main__':show(load(sys.argv[1]if len(sys.argv)>1 else 'pilot'))
