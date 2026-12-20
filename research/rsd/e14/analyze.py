"""Match E12 controls, keep equal program weights and show counterexamples."""
import csv,sys
from pathlib import Path
from statistics import geometric_mean as gm
if not __debug__:raise ValueError('Run without -O')
here=Path(__file__).resolve().parent
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
data=read(Path(sys.argv[1]) if len(sys.argv)>1 else here/'summary.csv')
by={(r['program'],r['predictor']):r for r in data}
assert len(data)==len(by)==55
hs=['pc','g6','g10','tagged','hybrid']
groups={}
for group,name in [('old','summary'),('extra','holdout')]:
    control=read(here.parent/'e12'/(name+'.csv'))
    refs={(r['program'],r['predictor']):r for r in control if r['service']=='1' and r['memory']=='native' and
        (r['predictor']!='tagged' or r['saved_provider']=='1')}
    progs=list(dict.fromkeys(r['program'] for r in data if r['group']==group))
    assert len(progs)==(5 if group=='old' else 6) and len(refs)==len(progs)*4
    groups[group]=progs
    for p in progs:
        for h in hs[:-1]:
            r,s=by[p,h],refs[p,h]
            for k in r.keys() & s.keys():
                assert r[k]==s[k],(p,h,k,r[k],s[k])
        t=by[p,'hybrid']
        assert int(t['updates'])==int(t['serviced']) and int(t['overflow'])==int(t['unmatched'])==0
        assert all(len({by[p,h][key] for h in hs})==1 for key in ('sha256','instructions','conditional','jumps_before_goal'))
def c(p,h):return int(by[p,h]['cycles'])
def d(p,h):return int(by[p,h]['direction_miss'])
def best(p):return min(c(p,h) for h in hs[:3])
groups['all']=groups['old']+groups['extra']
print('44 controls match E12. Entries below give cycles followed by retired conditional direction errors.')
for p in groups['all']:
    print(p,*(f'{h} {c(p,h)}/{d(p,h)}' for h in hs),'winner',min(hs,key=lambda h:c(p,h)))
for g,programs in groups.items():
    print('GROUP',g,'cycle change (geomean), wins/ties/losses, min/max changes, leave-one-out range')
    for h in hs:
        tests=['g10']
        if h in ('tagged','hybrid'):tests+=['pc','g6','best-direct']
        if h=='hybrid':tests+=['tagged']
        for vs in tests:
            if h==vs:continue
            ratios=[c(p,h)/(best(p) if vs=='best-direct' else c(p,vs)) for p in programs]
            loo=[gm(ratios[:i]+ratios[i+1:]) for i in range(len(ratios))]
            print(h,'vs',vs, f'{gm(ratios)-1:+.4%}',sum(x<1 for x in ratios),ratios.count(1),sum(x>1 for x in ratios),
                  *(f'{x-1:+.4%}' for x in (min(ratios),max(ratios),min(loo),max(loo))))
