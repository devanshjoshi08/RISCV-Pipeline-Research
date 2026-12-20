"""Offline checks on the archived results. Prints deterministic tables to stdout."""
import csv
from pathlib import Path
from statistics import geometric_mean

if not __debug__:
    raise RuntimeError("Checks require Python without -O")
root = Path(__file__).resolve().parent


def rows(name):
    with (root/name/'summary.csv').open() as f:
        return list(csv.DictReader(f))


def compare(rows_in):
    data = {}
    work = {}
    for r in rows_in:
        key = r['program'], r['predictor'], r['memory']
        signature = (r['instructions'], r['sha256'])
        assert work.setdefault(key[0], signature) == signature
        cycles = int(r['cycles'])
        assert data.setdefault(key, cycles) == cycles
    return data


def metric(vals):
    return f'{(geometric_mean(vals)-1):+.5%}'


def print_table(groups):
    for p in programs:
        print(p, *(groups[p, h, 'native'] for h in predictors),
              *(groups[p, h, 'selective'] - groups[p, h, 'native'] for h in predictors[1:]))


programs = ['edn', 'matmult-int', 'statemate', 'sglib-combined', 'huffbench']
predictors = ['pc', 'g6', 'g10', 'tagged']
control = compare(rows('E1') + [r for r in rows('E3') if r['predictor'] != 'tagged'] +
                  rows('corrected') + rows('E6') + rows('E8'))
print('Original sort. Cycles with six bits, ten bits, difference')
for mode in ('native', 'at8', 'at12', 'early', 'late', 'suppress', 'sweep', 'blind', 'selective'):
    a, b = (control['sort', h, mode] for h in predictors[1:3])
    print(mode, a, b, a-b)
for r in rows('E6'):
    h = r['predictor']
    natural = next(a for a in rows('E1') if a['predictor']==h and a['memory']=='native')
    assert r['first_writes'].split()[:-1] == natural['first_writes'].split()[:-1]
    assert r['first_writes'].split()[-1].startswith('455@')
    if (h, r['memory']) in [('g6','early'), ('g10','late')]:
        assert r['cycles'] == natural['cycles']
        assert int(r['first_writes'].split('@')[-1])+1 == int(natural['first_writes'].split('@')[-1])
seeds = compare(rows('E5'))
print('Seed, native g6 minus g10, sweep g6 minus g10')
for p in dict.fromkeys(k[0] for k in seeds):
    print(p, *(seeds[p,'g6',m] - seeds[p,'g10',m] for m in ('native','sweep')))
print('Program, native cycles for pc g6 g10 tagged, selective deltas for g6 g10 tagged')
layouts = [control]
for pad in ['4','64','256']:
    other = rows('E9/'+pad)
    assert len(other) == 35
    layouts.append(compare(other))
for pad, group in zip((0,4,64,256), layouts):
    print('Offset', pad)
    print_table(group)
    for h in predictors:
        print(h, 'native relative to g10', metric(group[p,h,'native']/group[p,'g10','native'] for p in programs))
print('Across four layouts. Equal weights within program. Wins / ties / losses vs ungated, wins vs best ungated')
for p in programs:
    winners = [','.join(h for h in predictors if g[p,h,'native']==min(g[p,j,'native'] for j in predictors)) for g in layouts]
    print(p, 'native winners', *winners)
    for h in predictors[1:]:
        ratios = [g[p,h,'selective']/g[p,h,'native'] for g in layouts]
        beats = sum(g[p,h,'selective'] < min(g[p,j,'native'] for j in predictors) for g in layouts)
        print(h, metric(ratios), sum(r<1 for r in ratios), ratios.count(1), sum(r>1 for r in ratios), beats)
for h in predictors[1:]:
    print(h, 'selective vs native across all layouts and kernels', metric(
        g[p,h,'selective']/g[p,h,'native'] for g in layouts for p in programs))
