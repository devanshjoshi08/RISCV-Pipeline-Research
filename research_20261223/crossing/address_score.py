from statistics import median
from pathlib import Path
from collections import defaultdict
import csv,sys
D=Path(__file__).resolve().parent
def read(seed):
    rows=defaultdict(dict);ref=defaultdict(set)
    for d in csv.DictReader((D/('address'+str(seed)+'.csv')).open()):
        i,s,o,l,b,p,h=[int(d[k])for k in 'rep delay old load base place hits'.split()]
        assert i not in rows[s,h,b,p,o,l]
        rows[s,h,b,p,o,l][i]=int(d['ns'])/int(d['n'])
        ref[i,s,h].add((d['aliases'],d['initial'],d['final']))
    assert len(rows)==384 and all(len(x)==9 for x in rows.values())
    assert all(len(v)==1 for v in ref.values())
    return rows
def show():
    ref=[read(s)for s in (sys.argv[1:]or['17','71'])]
    print('delay hits base place old 4 load medians seed17/71 (0 offset, 1 xzr, 2 x7=0, 3 unscaled)')
    for k in sorted({key[:-1]for key in ref[0]}):
        print(*k,*['/'.join('%.2f'%median(r[(*k,l)].values())for r in ref)for l in range(4)])
if __name__=='__main__':show()
