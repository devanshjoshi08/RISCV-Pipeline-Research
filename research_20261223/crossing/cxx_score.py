from collections import defaultdict
import csv,sys
from pathlib import Path
from statistics import median
D=Path(__file__).resolve().parent
def main(seed):
    known=defaultdict(set)
    for v in ['normal','serial']:
        cells=defaultdict(dict)
        with (D/f'{v}{seed}.csv').open()as f:
            for r in csv.DictReader(f):
                d,m,h,rep=[int(r[k])for k in ['depth','mode','hits','rep']]
                assert rep not in cells[d,h,m]
                cells[d,h,m][rep]=int(r['ns'])/int(r['n'])
                known[d,h,rep].add((r['start'],r['aliases'],r['final']))
        assert len(cells)==64 and all(len(rows)==23 for rows in cells.values())
        print(v,'d h reload ternary mask moved paired_win_ternary paired_win_mask paired_win_moved')
        for d,h in sorted({k[:2] for k in cells}):
            vals=[cells[d,h,m]for m in range(4)]
            print(d,h,*['%.3f'%median(x.values()) for x in vals],*[sum(vals[0][i]>x[i] for i in vals[0])for x in vals[1:]])
    assert len(known)==368 and all(len(x)==1 for x in known.values())
if __name__=='__main__':main(sys.argv[1])
