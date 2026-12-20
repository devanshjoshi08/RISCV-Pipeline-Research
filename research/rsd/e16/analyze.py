"""Compare fixed E14 predictors across every original and relocated image."""
from pathlib import Path
import csv,sys
from statistics import geometric_mean as gm
if not __debug__:raise SystemExit('Run without -O')
here=Path(__file__).resolve().parent
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
hs=('pc','g6','g10','hybrid','tagged')
pads=(0,4,64,256)
data={}
groups={}
for pad in pads:
    folder=here/str(pad) if pad else here.parent/'e14'
    records=rows(folder/'summary.csv')
    assert len(records)==55
    checks={}
    for group,src,reference in [('old','old','branch_reference'),('extra','ext','branch_holdout')]:
        for r in rows(folder/(src+'-branches.csv') if pad else here.parent/'e12'/(reference+'.csv')):
            checks[r['program']]=r
            assert groups.setdefault(r['program'],group)==group
    for r in records:
        p=r['program']
        k=pad,p,r['predictor']
        assert r['group']==groups[p] and k not in data
        assert r['unmatched']==r['overflow']=='0' and int(r['accepted'])==int(r['serviced'])+int(r['pending'])
        assert int(r['updates'])==(int(r['serviced']) if r['predictor']=='hybrid' else 0)
        assert all(r[x]==checks[p][x] for x in ['instructions','conditional','sha256'])
        assert int(r['jumps_before_goal'])==int(checks[p]['jal_before_goal'])+int(checks[p]['jalr_before_goal'])
        data[k]=r
assert len(groups)==11 and len(data)==220
def cycles(l,p,h):return int(data[l,p,h]['cycles'])
def avg(p,h):return gm(cycles(l,p,h) for l in pads)
def fmt(r):return f'{r-1:+.4%}'
print('Equal weight within workload across 4 layouts and across workloads. Ties recorded in winner sets.')
print('Program, fastest fixed predictor(s), winners by offset 0/4/64/256, overhead against best fixed for',*hs)
for p in groups:
    assert len({data[l,p,'pc']['sha256'] for l in pads})==4
    assert len({data[l,p,'pc']['instructions'] for l in pads})==1
    best=min(avg(p,h) for h in hs)
    winners=['/'.join(h for h in hs if cycles(l,p,h)==min(cycles(l,p,k) for k in hs)) for l in pads]
    print(p,'/'.join(h for h in hs if avg(p,h)==best),*winners,*(fmt(avg(p,h)/best) for h in hs))
for g in ('extra','old','all'):
    sample=[p for p in groups if g in ('all',groups[p])]
    print('GROUP',g,'geometric mean, workload wins/ties/losses, min/max, leave-one-out range')
    for h,vs in [('pc','g10'),('g6','g10'),('hybrid','g10'),('tagged','g10'),('tagged','hybrid'),('tagged','rest'),('hybrid','rest')]:
        ratios=[avg(p,h)/(min(avg(p,k) for k in hs if k!=h) if vs=='rest' else avg(p,vs)) for p in sample]
        loo=[gm(ratios[:i]+ratios[i+1:]) for i in range(len(ratios))]
        print(h,'vs',vs,fmt(gm(ratios)),sum(r<1 for r in ratios),ratios.count(1),sum(r>1 for r in ratios),
              fmt(min(ratios)),fmt(max(ratios)),fmt(min(loo)),fmt(max(loo)))
    for h in ['hybrid','tagged']:
        print('>=1% faster than each alternative across all four offsets',h,
              [p for p in sample if all(cycles(l,p,h)<=0.99*min(cycles(l,p,k) for k in hs if k!=h) for l in pads)])
print('Per-layout diagnostic. Negative favors tagged, positive favors hybrid.')
for p in groups:
    print(p,*(fmt(cycles(l,p,'tagged')/cycles(l,p,'hybrid')) for l in pads))
