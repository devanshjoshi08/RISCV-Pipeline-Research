"""Select all eligible paired ordinary runs before any intervention."""
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent


def select(path):
    with path.open(newline='') as f:
        grid = list(csv.DictReader(f))
    assert len(grid) == len({(r['program'], r['model']) for r in grid}) == 90
    assert all(sum(r['model'] == m for r in grid) == 45 for m in ('ct', 'cl'))
    for r in grid:
        if r['final_sets'] != 'different' or r['program'] == 'gsm_dec':
            continue
        assert r['raw_capped'] == r['p12_capped'] == '0'
        known = {}
        for side in ('raw', 'p12'):
            known[side] = {int(i): tuple(map(int, t.split('/'))) for i, t in
                           (z.split('@') for z in r[side+'_first'].split())}
        raw, p12 = known.values()
        assert set(raw)-set(p12) == set(map(int, r['raw_observed_only'].split()))
        assert set(p12)-set(raw) == set(map(int, r['p12_observed_only'].split()))
        indices = set(raw) ^ set(p12)
        if len(indices) != 1:
            continue
        i, = indices
        source = 'raw' if i in raw else 'p12'
        cycle, count = known[source][i]
        assert 0 <= i < 1024 and 0 < count <= int(r['instructions'])
        yield dict(cohort=r['cohort'], program=r['program'], model=r['model'],
                   focus=i, source=source, first_cycle=cycle, force_at=count,
                   raw_cycles=r['raw_cycles'], p12_cycles=r['p12_cycles'],
                   delta_direction_misses=r['delta_direction_misses'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    selected = list(select(Path(sys.argv[1]) if len(sys.argv) == 2 else here.parent/'divergence.csv'))
    writer = csv.DictWriter(sys.stdout, list(selected[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(selected)
