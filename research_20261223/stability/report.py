from collections import defaultdict
from pathlib import Path
import csv,statistics,sys
D=Path(__file__).resolve().parent
def read(n):return list(csv.DictReader((D/n).open()))
def total(rows,k):return sum(int(r[k]) for r in rows)
def report(t):
    rows=read(t+'_tape.csv')
    meta=read(t+'_controls.csv')
    cases=set(r['trace']for r in meta)
    print(t,len(cases),'cases',total(meta,'conditions'),'scored conditions',total(meta,'misses'),'misses',total(meta,'draws'),'training draws with warmup')
    g=defaultdict(list);ctrl={}
    for r in rows:
        assert r['trace'] in cases
        m=int(r['mode']);g[m].append(r)
        key=(r['trace'],r['kind'],r['fired'])
        if m==0:ctrl[key]=r
        elif m in [3,6,7]:
            assert all(r[k]==ctrl[key][k] for k in ['base','n','direct'])
    print('mode, trials, changed trials, direction diffs, net absolute sum, max absolute, provider diff, score diff, missing, last 1M+, median first direction change')
    for k,v in sorted(g.items()):
        d=[abs(int(r['base'])-int(r['alter'])) for r in v]
        first=[int(r['first'])for r in v if int(r['diff'])>0]
        print(k,len(v),len(first),total(v,'diff'),sum(d),max(d),total(v,'provider_diff'),total(v,'sum_diff'),total(v,'missing'),total(v,'d5'),statistics.median(first) if first else None)
    return g
if __name__=='__main__':
    for n in sys.argv[1:] or ['pilot_64_0','transfer_64_0']:report(n)
    for k in ['0','1']:
        v=[r for r in read('pilot_votes.csv') if r['rng']==k]
        seeds=[sum(int(r['seed'+str(j)]) for r in v)for j in range(9)]
        print(k,'seeds',min(seeds),statistics.mean(seeds),max(seeds),'vote 3/5/7/9/conf9',*[total(v,w)for w in ['vote3','vote5','vote7','vote9','weighted9']])
