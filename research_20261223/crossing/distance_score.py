from pathlib import Path
from collections import defaultdict
from statistics import median
import csv,sys
D=Path(__file__).resolve().parent
def read(seed):
    cells=defaultdict(list);ref=defaultdict(set)
    for r in csv.DictReader((D/('distance'+seed+'.csv')).open()):
        d,p,g,h=[int(r[k])for k in 'delay pad gap hits'.split()]
        cells[d,p,g,h].append(int(r['ns'])/int(r['n']))
        ref[d,h,r['rep']].add((r['final'],r['initial'],r['aliases']))
    assert len(cells)==672 and all(len(v)==7 for v in cells.values())and all(len(v)==1 for v in ref.values())
    return {k:median(t)for k,t in cells.items()}
def run():
    values=[read(s)for s in sys.argv[1:]or('137','223')]
    for d in (1,5):
        print('multiply',d,'medians by gap and pad. columns use p=0..7. slash separates binary layouts.')
        for h in [0,32,63]:
            print('h',h)
            for g in range(8+2*d):
                vals=[[t[d,p,g,h]for t in values]for p in range(8)]
                print(g,'%.2f'%median(sum(vals,[])),*['/'.join('%.1f'%v for v in row) for row in vals])
if __name__=='__main__':run()
