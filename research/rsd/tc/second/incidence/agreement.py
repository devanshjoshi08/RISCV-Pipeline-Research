"""Compare reductions in fixed-context ambiguity to actual whole-program direction changes."""
from pathlib import Path
import csv
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')
here = Path(__file__).resolve().parent
with (here/'incidence.csv').open(newline='') as f:
    rows = list(csv.DictReader(f))
names = [r['group'] for r in rows if r['programs']=='1' and r['mode']=='identity' and r['scope']=='all']
assert len(names) == len(set(names)) == 45
lookup = {(r['group'], r['mode'], r['scope']): r for r in rows}
assert len(lookup) == len(rows) == (45+4)*4*2
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow('candidate baseline scope measure delta_static delta_retired both_lower both_higher lower_static_higher_retired higher_static_lower_retired static_only retired_only both_tie'.split())
for m, ref in [('code','identity'), ('code','shuffled'), ('stride','identity'), ('shuffled','identity')]:
    for scope in ('family','all'):
        for metric in ('projected_floor','native_floor'):
            tally = [0]*7
            delta1 = delta2 = 0
            for p in names:
                x, y = lookup[p,m,scope], lookup[p,ref,scope]
                a = int(x[metric])-int(y[metric])
                b = int(x['whole_errors'])-int(y['whole_errors'])
                delta1 += a
                delta2 += b
                if a and b:
                    pos = (0 if a < 0 else 1) if a*b > 0 else (2 if a < 0 else 3)
                else:
                    pos = 4 if a else (5 if b else 6)
                tally[pos] += 1
            assert delta1 == int(lookup['all45',m,scope][metric]) - int(lookup['all45',ref,scope][metric])
            assert delta2 == int(lookup['all45',m,scope]['whole_errors']) - int(lookup['all45',ref,scope]['whole_errors'])
            writer.writerow([m,ref,scope,metric,delta1,delta2,*tally])
