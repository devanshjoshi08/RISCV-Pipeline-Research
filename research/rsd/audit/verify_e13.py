"""Audit E13 raw output without running RSD or importing the experiment driver.

python3 -B audit/verify_e13.py /tmp/rsd-e13 [old extra sort]
Use --partial to inspect completed logs while the jobs are still running.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import re

HERE = Path(__file__).resolve().parents[1]
GROUPS = ('old', 'extra', 'sort')
PREDICTORS = {'pc': 0, 'g6': 6, 'g10': 10, 'tagged': 10}
POLICY = dict(native=0, empty=0, sweep=0, selective=0, commit=1,
              wait=2, loadtag=3, pair=4, pairgate=4)
MEASURES = {
    'cycles': 'Elapsed cycles', 'instructions': 'Num of committed RISC-V-ops',
    'branch_recoveries': 'Num of branch prediction misses',
    'decode_flushes': 'Num of branch prediction misses detected on decode',
    'memory_recoveries': 'Num of memory dependency prediction misses',
}
# R0 sort_24_10_0, also identical to sort_24_6_0. Previously checked against Unicorn.
SORT_GPRS = [
    0, 0x100c, 0x80020000, 0, 0, 24, 0x3c6ef35f, 0, 0, 0, 0x5059, 0x3f,
    0x8001fef0, 0x724f7237, 0x376, 0x5059, 0x31, 0x372, *([0]*8),
    0x78858, 24, 0x19660d, 0x8001feec, 0x3f, 0x40,
]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def references():
    images = {g: {} for g in GROUPS}
    historical = defaultdict(list)
    for group, directory, csv_name in [('old', 'workloads', 'runs.csv'),
                                        ('extra', 'holdout', 'manifest.csv')]:
        obj = HERE/directory
        manifest = read(obj/csv_name)
        for r in read(obj/'reference.csv'):
            p = r['program']
            n = int(r['instructions'])
            sums = {m['hex_sha256'] for m in manifest if m['program'] == p
                    and int(m['instructions']) == n}
            assert len(sums) == 1 and r['a0'] == '600d0001' and int(r['corrupt_a0'], 16) == 0
            regs = [int(x, 16) for x in r['x0_through_x31'].split()]
            assert len(regs) == 32 and regs[10] == 0x600d0001
            images[group][p] = (sums.pop(), n, regs)
    sort = [r for r in read(HERE/'preliminary/r24/runs.csv')
            if r['program'] == 'sort' and r['calls'] == '24' and r['reread'] == '0']
    identity = {(r['hex_sha256'], int(r['instructions'])) for r in sort}
    assert len(identity) == 1 and len(SORT_GPRS) == 32
    images['sort']['sort'] = (*identity.pop(), SORT_GPRS)
    assert [len(images[g]) for g in GROUPS] == [5, 6, 1]
    for phase in ['E1', 'E3', 'corrected', 'E8']:
        for r in read(HERE/'experiments'/phase/'summary.csv'):
            if phase == 'E3' and r['predictor'] == 'tagged':
                continue  # Superseded tagged comparator.
            if r['memory'] in POLICY:
                historical[r['program'], r['predictor'], r['memory']].append((phase, r))
    for group, path in [('old', 'workloads/runs.csv'), ('sort', 'preliminary/memory.csv')]:
        for r in read(HERE/path):
            p = r.get('program', 'sort')
            m = {'fixed-empty': 'empty', 'adaptive': 'native'}.get(r['memory'])
            if m:
                historical[p, 'g'+r['history'], m].append((path, r))
    return images, historical


def one(lines, prefix):
    matches = [s[len(prefix):] for s in lines if s.startswith(prefix)]
    assert len(matches) == 1, (prefix, matches)
    return matches[0]


def audit_case(d, group, key, image, prior):
    p, h, m = key
    digest, n, regs = image
    assert sha256((d/'code.hex').read_bytes()).hexdigest() == digest, 'hex digest'
    actual = [int(x, 16) for x in (d/'reg.out.hex').read_text().split()]
    assert actual == regs + [0x1004] + [0]*32, 'GPR, PC or FP mismatch'
    log = (d/'sim.log').read_text()
    assert 'Assertion failed' not in log and '%Error' not in log, 'RTL error'
    # Exclude the many per-cycle progress messages.
    lines = [s for s in log.splitlines() if s and s[0].isalpha()]
    gated = m in ('selective', 'pairgate')
    assert one(lines, 'Simulation result: ') == 'pc_goal'
    assert one(lines, 'PROBE ') == f'bits {PREDICTORS[h]} reread 0'
    assert one(lines, 'MDMODE ') == f'{int(m=="empty")} PRESET -1 -1 -1 -1'
    assert one(lines, 'SETTING ') == f'-1 455 {int(m=="sweep")}'
    assert int(one(lines, 'GATE ')) == int(gated)
    assert int(one(lines, 'POLICY ')) == POLICY[m]
    erased = int(one(lines, 'ERASED '))
    assert (erased > 0) == (m == 'sweep')
    tag, train, hits, allocations = map(int, one(lines, 'TAGSTATS ').split())
    assert tag == (h == 'tagged')
    assert (0 < hits < train and allocations > 0) if tag else (train == hits == allocations == 0)
    counts = {field: int(one(lines, label+':')) for field, label in MEASURES.items()}
    assert counts['instructions'] == n, 'retired instructions'
    markers = [s.split()[1:] for s in lines if s.startswith('MARKER ')]
    assert [int(x[0], 16) for x in markers] == [0x1008, 0x100c]*(24 if p == 'sort' else 1)
    windows = tuple((int(x[1]), int(x[2])) for x in markers)
    if p == 'sort':
        assert all(b[1]-a[1] == 218535 for a, b in zip(windows[::2], windows[1::2]))

    req, writes, skipped, retired = map(int, one(lines, 'TRAIN ').split())
    loads, flagged, nonempty, edges, raw = map(int, one(lines, 'MASKS ').split())
    assert 0 <= retired <= req and 0 <= skipped <= req
    assert 0 <= nonempty <= flagged <= loads and nonempty <= edges <= raw
    assert (edges > 0) == (nonempty > 0)
    assert m in ('pair', 'pairgate') or edges == raw
    if m == 'wait':
        assert loads == flagged
    if m == 'empty':
        assert writes == flagged == raw == 0
    elif m == 'commit':
        assert writes == retired
    else:
        assert writes == req - skipped
    if not gated:
        assert skipped == 0

    def events(prefix):
        return [tuple(map(int, s.split()[1:])) for s in lines if s.startswith(prefix+' ')]

    requests, applied, overlap = events('REQUEST'), events('APPLIED'), events('INTERSECT')
    assert len(requests) == min(req, 40)
    assert [x[0] for x in requests] == sorted(set(x[0] for x in requests))
    assert [x[0] for x in applied] == sorted(set(x[0] for x in applied))
    assert [(c-1, i) for c, r, i in requests[:20]] == [
        (int(c), int(i)) for c, i in re.findall(r'^MD_EVENT (\d+) index (\d+)$', log, re.M)]
    assert len({x[0] for x in overlap}) == len(overlap) <= req
    blocked = set()
    for t, ix, ptr, head, tail, full, skip in overlap:
        assert full in (0, 1) and all(0 <= j < 64 for j in (ptr, head, tail))
        if req <= 40 or t <= requests[-1][0]:
            assert (t, ix) in {(c, i) for c, r, i in requests}
        flushed = (head <= ptr < tail) if head <= tail else (ptr >= head or ptr < tail)
        assert skip == int(gated and (full or flushed))
        if skip:
            blocked.add(t)
    assert len(blocked) == skipped
    if m == 'commit':
        # The first 40 requests are logged. A delayed write can fall outside this prefix.
        pending = Counter()
        ordered = [(c, 1, i) for c, r, i in requests]
        ordered.extend((c, 0, i) for c, r, i, flag in applied)
        for c, new, index in sorted(ordered):
            pending[index] += 1 if new else -1
            assert pending[index] >= 0, ('commit before matching request', c, index)
        assert len(applied) <= writes and (req >= 40 or len(applied) == writes)
    else:
        expected = [] if m == 'empty' else [(c, r, i, 0) for c, r, i in requests if c not in blocked]
        assert applied == expected, 'write prefix'
    assert all(not flag for c, r, i, flag in applied), 'unexpected injection'
    row = dict(group=group, program=p, predictor=h, memory=m, **counts, requests=req,
               writes=writes, skips=skipped, retired_requests=retired, dispatch_loads=loads,
               flagged=flagged, nonempty_masks=nonempty, edges=edges, unfiltered_edges=raw,
               sha256=digest)
    extras = dict(first_writes=' '.join(f'{i}@{c}' for c, r, i, f in applied),
                  tag_train=train, tag_hits=hits, tag_alloc=allocations, erases=erased,
                  intersections=len(overlap), hex_sha256=digest)
    for source, control in prior:
        for column, value in {**row, **extras}.items():
            if column in control and column != 'memory':
                assert control[column] == str(value), (source, column, control[column], value)
    return row, windows, len(applied), len(requests)


def key_of(row):
    return row['program'], row['predictor'], row['memory']


def verify_group(directory, group, images, historical, partial):
    wanted = {(p, h, m) for p in images for h in PREDICTORS for m in POLICY}
    table = directory/'summary.csv'
    have_table = table.exists()
    if have_table:
        rows = read(table)
        by_key = {key_of(row): row for row in rows}
        assert len(rows) == len(by_key) == len(wanted) and set(by_key) == wanted, table
    elif not partial:
        raise FileNotFoundError(table)
    checks, n_prior, n_refs, n_req, n_wr = {}, 0, 0, 0, 0
    for key in sorted(wanted):
        d = directory/'_'.join(key)
        if not have_table and partial and not (d/'reg.out.hex').is_file():
            continue
        try:
            row, windows, observed_writes, observed_requests = audit_case(
                d, group, key, images[key[0]], historical.get(key, []))
            if have_table:
                assert by_key[key] == {k: str(v) for k, v in row.items()}, 'summary CSV'
            n_prior += int(key in historical)
            n_refs += len(historical.get(key, []))
            n_req += observed_requests
            n_wr += observed_writes
            checks[key] = (row, windows)
        except Exception as exc:
            raise RuntimeError(f'{d}: {exc!r}') from exc
    for (p, h, m), (r, windows) in checks.items():
        other = {'selective': 'native', 'pairgate': 'pair'}.get(m)
        if other and not r['skips'] and (p, h, other) in checks:
            original, times = checks[p, h, other]
            assert dict(r, memory=other) == original and times == windows, (p, h, m, 'inactive gate')
    records = [r for r, _ in checks.values()]
    print(f'{group}: {len(records)}/{len(wanted)} raw runs checked, '
          f'{sum(len(w)//2 for r,w in checks.values())} windows, '
          f'{n_prior} prior conditions ({n_refs} archived comparisons). '
          + ('All CSV fields match.' if have_table else 'CSV pending.'))
    print('  Detailed prefixes cover', n_req, 'of', sum(r['requests'] for r in records),
          'requests and', n_wr, 'of', sum(r['writes'] for r in records), 'writes.')
    mismatch = [key for key, (r, w) in checks.items() if r['retired_requests'] != r['memory_recoveries']]
    print('  Retired-request vs memory-recovery count differences:', len(mismatch), *mismatch[:4])
    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path('/tmp/rsd-e13'))
    parser.add_argument('groups', nargs='*', metavar='GROUP')
    parser.add_argument('--group', action='append', choices=GROUPS)
    parser.add_argument('--partial', action='store_true')
    args = parser.parse_args()
    groups = list(dict.fromkeys(args.groups + (args.group or []))) or list(GROUPS)
    if not set(groups) <= set(GROUPS):
        parser.error(f'Groups must be drawn from {GROUPS}')
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    images, history = references()
    total = sum(verify_group(args.root/g, g, images[g], history, args.partial) for g in groups)
    print('Complete logs audited:', total)


if __name__ == '__main__':
    main()
