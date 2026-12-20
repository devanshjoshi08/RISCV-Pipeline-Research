"""Offline validation and within-program summaries for E10."""
import csv
from pathlib import Path
from statistics import geometric_mean as gm

if not __debug__:
    raise ValueError('Enable checks')
base = Path(__file__).resolve().parent
with (base/'jump.csv').open() as f:
    data = list(csv.DictReader(f))
rows = {(int(r['pad']), r['program'], r['predictor'], int(r['jump'])): r for r in data}
assert len(rows) == len(data) == 240
pads = (0,4,64,256)
predictors = ('pc','g6','g10','tagged')
programs = ('edn','matmult-int','statemate','sglib-combined','huffbench')
for pad in pads:
    control = base/'E9'/str(pad) if pad else base/'corrected'
    with (control/'summary.csv').open() as f:
        refs = {(r['program'], r['predictor']):r for r in csv.DictReader(f) if r['memory']=='native'}
    for p in programs:
        for h in predictors:
            old = refs[p,h]
            original = rows[pad,p,h,0]
            assert all(original[k]==old[k] for k in original.keys() & old.keys())
            for m in (1,2):
                assert all(rows[pad,p,h,m][k]==old[k] for k in ['instructions','sha256'])

def report(sample, h, m, alt, n):
    def ratios(k):
        return [int(rows[l,p,h,m][k])/int(rows[l,p,alt,n][k]) for p in sample for l in pads]
    cycles = ratios('cycles')
    print(h, m, 'vs', alt, n, *(f'{gm(ratios(k))-1:+.4%}' for k in ('cycles','branch_recoveries','decode_flushes')),
          sum(x<1 for x in cycles),cycles.count(1),sum(x>1 for x in cycles))

for sample in [(p,) for p in programs]+[programs]:
    print(*sample)
    print('Cycles, backend recoveries, decode flushes (geometric mean change), cycle wins ties losses')
    for h in predictors:
        for m in [1,2]:
            report(sample,h,m,h,0)
    for m in [0,1,2]:
        report(sample,'tagged',m,'g10',m)
print('Worst cycle regression and largest saving against same predictor in stock mode')
for h in predictors:
    for m in [1,2]:
        changes=[(int(rows[l,p,h,m]['cycles'])/int(rows[l,p,h,0]['cycles'])-1,p,l) for p in programs for l in pads]
        print(h,m,*[f'{x:+.4%} {p} {l}' for x,p,l in [max(changes),min(changes)]])
