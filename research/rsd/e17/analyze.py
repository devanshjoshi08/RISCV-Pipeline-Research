"""Paired E17 comparisons with equal weights per program and within each layout set."""
import csv,sys
from pathlib import Path
from statistics import geometric_mean as gm
if not __debug__:raise ValueError('Run without -O')
root=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]) if len(sys.argv)>1 else root/'e17'
def rows(path):
    with path.open() as f:return list(csv.DictReader(f))
def f(r):return f'{r-1:+.4%}'
pads=(0,4,64,256)
basic=('local','global','hybrid','tagged')
direct=('pc','g6','g10')
grid={(h,j,0) for j in (0,2) for h in basic}|{(h,2,0) for h in direct}|{(h,2,1) for h in basic[2:]}
data={}
groups={}
for l in pads:
    inp=root/'e16'/str(l) if l else root/'e14'
    controls={(r['program'],r['predictor']):r for r in rows(inp/'summary.csv')}
    batch=rows(src/str(l)/'summary.csv')
    assert len(batch)==143
    for r in batch:
        p=r['program']
        h,j,w=r['predictor'],int(r['jump']),int(r['sweep'])
        k=(l,p,h,j,w)
        assert k not in data and (h,j,w) in grid
        data[k]=r
        assert groups.setdefault(p,r['group'])==r['group']
        assert r['unmatched']==r['overflow']=='0' and int(r['accepted'])==int(r['serviced'])+int(r['pending'])
        assert int(r['updates'])==(int(r['serviced']) if h in basic[:3] else 0)
        assert all(r[x]==controls[p,'hybrid'][x] for x in ('instructions','sha256','conditional','jumps_before_goal'))
        if j==0 and h in basic[2:]:
            assert all(r[x]==v for x,v in controls[p,h].items())
assert len(data)==572 and len(groups)==11
def val(l,p,h,j=2,w=0,key='cycles'):return int(data[l,p,h,j,w][key])
def avg(p,h,j=2,w=0,key='cycles'):return gm(val(l,p,h,j,w,key) for l in pads)
def report(sample,label,a,b):
    ratios=[a(p)/b(p) for p in sample]
    loo=[gm(ratios[:i]+ratios[i+1:]) for i in range(len(ratios))]
    print(label,f(gm(ratios)),sum(x<1 for x in ratios),ratios.count(1),sum(x>1 for x in ratios),
          f(min(ratios)),f(max(ratios)),f(min(loo)),f(max(loo)))
print('88 unchanged controls match. All 572 rows checked.')
print('Per-program cycles relative to g10 with jump mode 2. Geometric mean across layouts.')
print('program',*basic,*direct,'winner, tagged vs hybrid, tagged vs hybrid with clearing')
for p in groups:
    print(p,*(f(avg(p,h)/avg(p,'g10')) for h in basic+direct),
          min(basic+direct,key=lambda h:avg(p,h)),f(avg(p,'tagged')/avg(p,'hybrid')),
          f(avg(p,'tagged',2,1)/avg(p,'hybrid',2,1)))
for g in ('extra','old','all'):
    sample=[p for p in groups if g in ('all',groups[p])]
    print('GROUP',g,'cycle change, program wins/ties/losses, range, leave-one-out range')
    for j in (0,2):
        for a,b in [('hybrid','local'),('hybrid','global'),('tagged','hybrid'),('tagged','local'),('tagged','global')]:
            report(sample,f'jump {j} {a} vs {b}',lambda p:avg(p,a,j),lambda p:avg(p,b,j))
        report(sample,f'jump {j} hybrid vs hindsight best bank',lambda p:avg(p,'hybrid',j),
               lambda p:min(avg(p,k,j) for k in basic[:2]))
    for h in basic:
        report(sample,h+' mode 2 vs 0',lambda p:avg(p,h,2),lambda p:avg(p,h,0))
    for h in ('tagged','hybrid'):
        report(sample,h+' vs g10',lambda p:avg(p,h),lambda p:avg(p,'g10'))
        report(sample,h+' vs hindsight best alternative',lambda p:avg(p,h),
               lambda p:min(avg(p,k) for k in basic+direct if k!=h))
        print('Mode 2, at least 1% fewer cycles than each alternative on all layouts',h,
              [p for p in sample if all(val(l,p,h)<=.99*min(val(l,p,k) for k in basic+direct if k!=h) for l in pads)])
    report(sample,'mode 2 tagged vs hybrid after clearing',lambda p:avg(p,'tagged',2,1),lambda p:avg(p,'hybrid',2,1))
print('Mode 2, tagged vs hybrid. Within-program totals for four layouts, native only.')
for p in groups:
    print(p,*(key+' '+str(sum(val(l,p,'tagged',key=key) for l in pads))+'/'+str(sum(val(l,p,'hybrid',key=key) for l in pads))
              for key in ['direction_miss','target_miss','jump_miss_before_goal','decode_flushes','memory_recoveries']))
print('Mode 2 tagged vs hybrid rank reversals with clearing, first native then cleared')
for p in groups:
    for l in pads:
        xs=[val(l,p,'tagged',2,w)/val(l,p,'hybrid',2,w) for w in (0,1)]
        if (xs[0]-1)*(xs[1]-1)<0:print(p,l,*map(f,xs))
print('Offline selection bounds for these measured independent runs only')
for j,w in ((0,0),(2,0),(2,1)):
    for sample in (('old',),('extra',),('old','extra')):
        ps=[p for p in groups if groups[p] in sample]
        opts=('hybrid','tagged')
        fixed=min(gm(avg(p,h,j,w) for p in ps) for h in opts)
        choose_program=gm(min(avg(p,h,j,w) for h in opts) for p in ps)
        choose_image=gm(min(val(l,p,h,j,w) for h in opts) for p in ps for l in pads)
        print('jump',j,'sweep',w,'/'.join(sample),'one choice per program',f(choose_program/fixed),
              'one per image',f(choose_image/fixed))
print('Mode 2 hybrid vs forced global, per-layout cycle change and retired direction error change')
for p in groups:
    print(p,*(f(val(l,p,'hybrid')/val(l,p,'global'))+'/'+str(val(l,p,'hybrid',key='direction_miss')-val(l,p,'global',key='direction_miss')) for l in pads))
