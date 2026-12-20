"""Audit E8 logs against known ROMs and prior controls. No simulation required."""
import csv
from statistics import geometric_mean
from hashlib import sha256
from pathlib import Path
import re
import sys

if not __debug__:
    raise RuntimeError('Do not use Python -O')
base = Path(__file__).resolve().parents[1]
raw = Path(sys.argv[1]).resolve()
sort_regs = Path(sys.argv[2])/'r24/sort_24_10_0/reg.out.hex'
cases = ('sort', 'edn', 'matmult-int', 'statemate', 'sglib-combined', 'huffbench')
modes = {'native': 0, 'selective': 1, 'blind': 2}
histories = {6: 'g6', 10: 'g10', 99: 'tagged'}


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


controls = {}
for test in ['E1', 'E3', 'corrected']:
    for r in rows(base/'experiments'/test/'summary.csv'):
        if test == 'E3' and r['predictor'] == 'tagged':
            continue  # The original tagged baseline was superseded.
        if r['memory'] in ('native', 'sweep'):
            controls[r['program'], r['predictor'], r['memory']] = r
regs = {r['program']: [int(x, 16) for x in r['x0_through_x31'].split()] + [0x1004]
        for r in rows(base/'workloads/reference.csv')}
regs['sort'] = [int(x, 16) for x in sort_regs.read_text().splitlines()[:33]]


def examine(program, hist, mode):
    key = f'{program}_{hist}_{mode}'
    root = raw/key
    log = (root/'sim.log').read_text()
    text = log.splitlines()
    assert 'Simulation result: pc_goal' in text, key
    assert 'MDMODE 0 PRESET -1 -1 -1 -1' in text and 'ERASED 0' in text, key
    assert 'SETTING -1 455 0' in text and f'GATE {modes[mode]}' in text, key
    assert f'PROBE bits {min(hist,10)} reread 0' in text, key
    tag = next(s for s in text if s.startswith('TAGSTATS ')).split()[1:]
    assert int(tag[0]) == int(hist == 99)
    native = controls[program, histories[hist], 'native']
    image = sha256((root/'code.hex').read_bytes()).hexdigest()
    assert image == native['sha256'] == controls[program, 'pc', 'native']['sha256']
    dump = [int(x, 16) for x in (root/'reg.out.hex').read_text().splitlines()]
    assert dump == regs[program] + [0]*32, key
    stats = dict((k, int(v)) for k, v in re.findall(
        r'^(Num of [^:\n]+|Elapsed cycles): +([0-9]+)$', log, re.M))
    n = stats['Num of committed RISC-V-ops']
    assert n == int(native['instructions'])
    cycles = stats['Elapsed cycles']

    def events(label):
        return [tuple(map(int, s.split()[1:])) for s in text if s.startswith(label+' ')]

    req, applied, matches = events('REQUEST'), events('APPLIED'), events('INTERSECT')
    assert len(req) < 40 and len({c for c, n, i in req}) == len(req), key
    assert [(c-1, i) for c, n, i in req[:20]] == [
        (int(c), int(i)) for c, i in re.findall(r'^MD_EVENT (\d+) index (\d+)$', log, re.M)]
    suppressed, flushed = set(), set()
    assert len({t for t, *_ in matches}) == len(matches)
    for t, index, store, head, tail, full, skip in matches:
        assert (t, index) in {(c, i) for c, n, i in req}
        assert all(0 <= p < 64 for p in [store, head, tail])
        assert full in (0, 1)
        # Build explicit half-open ranges, including circular wrap and the full case.
        slots = set(range(64)) if full else (set(range(head, tail)) if head <= tail
                                              else set(range(head, 64)) | set(range(tail)))
        if store in slots:
            flushed.add(t)
        if mode == 'blind' or (mode == 'selective' and store in slots):
            suppressed.add(t)
        assert skip == int(t in suppressed), (key, t)
    assert [(c, n, i, 0) for c, n, i in req if c not in suppressed] == applied, key
    marks = [s.split()[1:] for s in text if s.startswith('MARKER ')]
    assert len(marks) == (48 if program == 'sort' else 2)
    assert [int(x[0], 16) for x in marks] == [0x1008, 0x100c]*(len(marks)//2)
    events_text = ' '.join(f'{i}@{c}' for c, n, i, inj in applied)
    fields = dict(cycles=cycles, instructions=n,
                  branch_recoveries=stats['Num of branch prediction misses'],
                  decode_flushes=stats['Num of branch prediction misses detected on decode'],
                  memory_recoveries=stats['Num of memory dependency prediction misses'],
                  first_writes=events_text, tag_train=tag[1], tag_hits=tag[2], tag_alloc=tag[3],
                  sha256=image)
    if mode == 'native':
        assert all(str(v) == native[k] for k, v in fields.items()), key
    return (fields, req, applied, marks, stats, matches, flushed, suppressed)


all_rows, parsed = [], {}
for program in cases:
    for hist, predictor in histories.items():
        for mode in modes:
            data = examine(program, hist, mode)
            parsed[f'{program}_{hist}_{mode}'] = data
            f, req, applied, marks, stats, matches, flushed, suppressed = data
            if mode == 'native':
                baseline = data
            else:
                # A gate that never fired must leave counters, writes and windows unchanged.
                if not suppressed:
                    assert data[:5] == baseline[:5], (program, predictor, mode)
                else:
                    first = min(suppressed)
                    assert [x for x in req if x[0] <= first] == [
                        x for x in baseline[1] if x[0] <= first]
            pc = int(controls[program, 'pc', 'native']['cycles'])
            tagged = int(controls[program, 'tagged', 'native']['cycles'])
            sweep = int(controls[program, predictor, 'sweep']['cycles'])
            native = baseline[0]['cycles']
            cyc = f['cycles']
            all_rows.append(dict(program=program, predictor=predictor, mode=mode, cycles=cyc,
                                 native=native, sweep=sweep, pc_native=pc, tagged_native=tagged,
                                 delta_tagged=cyc-tagged, delta_native=cyc-native,
                                 delta_sweep=cyc-sweep, delta_pc=cyc-pc, requests=len(req),
                                 intersections=len(matches), in_flush_range=len(flushed),
                                 skipped=len(suppressed), writes=len(applied),
                                 blocked_indices=' '.join(str(i) for c, n, i in req if c in suppressed)))
            print(program, predictor, mode, cyc, 'delta', cyc-native, 'skips', len(suppressed), flush=True)
summary = rows(raw/'summary.csv')
assert len(summary) == len(parsed) == 54 and {s['id'] for s in summary} == set(parsed)
for s in summary:
    f, _, _, _, _, matches, _, suppressed = parsed[s['id']]
    assert all(str(v) == s[k] for k, v in f.items())
    assert len(matches) == int(s['intersections']) and len(suppressed) == int(s['skips'])
calls = rows(raw/'calls.csv')
assert len(calls) == 9*(24+5)
for key, data in parsed.items():
    marks = data[3]
    windows = [s for s in calls if s['id'] == key]
    assert len(windows)*2 == len(marks)
    for j, w in enumerate(windows):
        a, b = marks[2*j:2*j+2]
        assert w['start'] == a[1] and w['finish'] == b[1]
        assert int(w['cycles']) == int(b[1])-int(a[1]) and int(w['iteration']) == j+1
if len(sys.argv) < 4:
    destination = raw/'e8_comparisons.csv'
else:
    destination = Path(sys.argv[3])
with destination.open('w', newline='') as output:
    writer = csv.DictWriter(output, fieldnames=list(all_rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(all_rows)
print('Verified', len(parsed), 'simulations and', len(calls), 'windows')

for predictor in histories.values():
    for mode in modes:
        group = [r for r in all_rows if r['program'] != 'sort' and
                 (r['predictor'], r['mode']) == (predictor, mode)]
        print(predictor, mode, 'Embench geometric mean cycle changes',
              *(f'{key} {geometric_mean(r["cycles"]/r[key] for r in group)-1:+.5%}'
                for key in ['native', 'pc_native', 'tagged_native', 'sweep']))
