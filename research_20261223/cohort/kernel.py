from pathlib import Path
from collections import defaultdict
import csv,sys,statistics
D=Path(__file__).resolve().parent
def report(precision):
    cells=defaultdict(list);paired=defaultdict(set)
    stem=D/f'kernel{precision}.csv'
    with stem.open() as f:
        for r in csv.DictReader(f):
            m=r.pop('method')
            x={k:int(v)for k,v in r.items()}
            assert x['width']==precision
            k=x['k']
            key=(k,m,x['prior'])
            cells[key].append(x)
            pair=(k,m,x['base'],x['lane'],x['rep'])
            paired[pair].add(tuple((i,v)for i,v in x.items()if i not in ('ns','prior')))
    assert len(cells)==24 and all(len(x)==1 for x in paired.values())
    assert all(len(v)==32*4*5 for v in cells.values())
    print(precision,len(paired),'same-seed precomputed and direct scans agree')
    print('K method accepted changes residual_draws p_draws max_proposals direct_mean_us median_us p95_us precomputed_mean_us')
    for k,m in sorted({a[:2]for a in cells}):
        rows=cells[k,m,0]
        n=sum(x['count']for x in rows)
        def avg(field):return sum(x[field]for x in rows)/n
        time=[v['ns']/v['count']/1e3 for v in rows]
        before=statistics.mean(x['ns']/x['count']/1e3 for x in cells[k,m,1])
        print(k,m,*[round(avg(s),4)for s in ('accepted','changed','surplus','target')],max(v['max_passes']for v in rows),
              *[round(v,3)for v in (statistics.mean(time),statistics.median(time),statistics.quantiles(time,n=20)[18],before)])
if __name__=='__main__':
    for w in (6,8):report(w)
