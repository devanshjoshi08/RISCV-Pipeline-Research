"""Compare cross-build and same-build arms only when streams and phase flags agree."""
from report import read,s
from collections import defaultdict
import sys

def assess(files,pairs):
    d=defaultdict(dict)
    for f in files:
        for r in read(f):
            k=int(r['mode']);n=r['case']
            assert k not in d[n]
            d[n][k]=r
    if 'verify'in files:assert all(d['tango'][2][k]==v for k,v in d['tango'][8].items()if k!='mode')
    print('files',*files,'intervals',len(d))
    for group in d.values():
        for k in ['trace_sha','stream','roi','hits','missed_t','hidden','forced','warm','wpath','rng','seed','prefetch','fast','reserve','n','start']:
            assert len({r[k]for r in group.values()})==1,(k,files)
    def rate(a,b):return int(b['instructions'])*int(a['cycles'])/(int(a['instructions'])*int(b['cycles']))
    pct=lambda vals:round(100*(s.geometric_mean(vals)-1),4)
    print('reference new Δhit_err Δcond Δtotal_miss ipc_percent wins drop1_min max group_equal')
    for left,right in pairs:
        ratios=[rate(c[left],c[right])for c in d.values()]
        drop=[pct(ratios[:i]+ratios[i+1:]) for i in range(len(ratios)) if len(ratios)>1]or [pct(ratios)]
        cohorts=defaultdict(list)
        for name,x in zip(d,ratios):cohorts[name.split('.')[0]].append(x)
        print(left,right,*(sum(int(c[left][k])-int(c[right][k])for c in d.values())for k in ['hit_err','cond','miss']),pct(ratios),sum(x>1 for x in ratios),min(drop),max(drop),pct([s.geometric_mean(l)for l in cohorts.values()]))
    print('case missed_T hit_failures[1,9,4] 1_to_9% 4_to_9% peak short_registered eligible actions[match,new,busy]')
    for name,c in d.items():
        r=c[9]
        print(name,r['missed_t'],*(c[k]['hit_err']for k in [1,9,4]),pct([rate(c[1],r)]),pct([rate(c[4],r)]),r['peak_short'],r['short_total'],r['eligible'],r['short_match'],r['short_new'],r['short_busy'])
if __name__=='__main__':
    assess(['pilot','early','short','verify'],[(k,9)for k in [0,1,2,3,4,5,7,10]]+[(1,5),(4,5),(7,5)])
    if 'later'in sys.argv:
        assert len(read('later'))==36
        assess(['later'],[(1,9),(4,9),(1,4)])
