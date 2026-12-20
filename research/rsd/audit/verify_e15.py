"""Check E15 from archived excerpts. Optional --raw checks extraction, ROMs and registers."""
import argparse
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELECTED = {'FETCH', 'RESOLVE', 'OVERRIDE', 'CORRECT', 'PROBE', 'SETTING', 'MARKER',
            'REQUEST', 'APPLIED', 'INTERSECT', 'Num', 'Simulation', 'Elapsed'}
BEHAVIOR = {'FETCH', 'RESOLVE', 'INTERSECT', 'REQUEST', 'APPLIED', 'MARKER'}


def read(path):
    return [tuple(s.split()) for s in path.read_text().splitlines() if s.strip()]


def records(trace, kind):
    return [r[1:] for r in trace if r[0] == kind]


def numeric(trace, kind):
    return [tuple(map(int, s)) for s in records(trace, kind)]


def counter(trace, key):
    value, = [int(r[-1]) for r in trace if ' '.join(r[:-1]) == key+':']
    return value


def divergence(a, b):
    series = [[r for r in trace if r[0] in BEHAVIOR] for trace in (a, b)]
    return next((i, x, y) for i, (x, y) in enumerate(zip(*series)) if x != y)


def windows(trace):
    marks = [(int(pc, 16), int(t), int(n)) for pc, t, n in records(trace, 'MARKER')]
    assert [x[0] for x in marks] == [0x1008, 0x100c]*24
    assert all(b[2]-a[2] == 218535 for a, b in zip(marks[::2], marks[1::2]))
    assert all(a[1] < b[1] for a, b in zip(marks, marks[1:]))
    return [(a[1], b[1]) for a, b in zip(marks[::2], marks[1::2])]


def audit(h, archive, raw):
    e1 = read(ROOT/'experiments/E1'/f'sort_{h}_native.txt')
    e6 = read(ROOT/'experiments/E6'/f'sort_{h}_{"early" if h==6 else "late"}.txt')
    e7 = read(ROOT/'experiments/E7'/f'events{h}.txt')
    (native_write, threshold, _, _), = [v for v in numeric(e1, 'APPLIED') if v[2] == 455]
    assert numeric(e6, 'SETTING') == [(threshold, 455, 0)]
    conflict = native_write - 1
    # Derive the target and the comparison interval from the earlier conflict archive.
    events = records(e7, 'EV')
    branch, = [r for r in events if int(r[0]) == conflict and r[1] == 'B' and r[7] == '1']
    assert branch[2] == '00001718' and branch[5:7] == ('1', '0') and branch[8] == '0000171c'
    sid = branch[3]
    store, = [r for r in events if int(r[0]) == conflict and r[1] == 'S' and r[6] == '1']
    load, = [r for r in events if int(r[0]) == conflict and r[1] == 'L' and r[2] == store[7]]
    assert load[5] == store[5] and (int(load[2], 16) >> 2) & 1023 == 455
    assert store[2] == '00001730' and load[2] == '0000171c'
    # E7 starts 100 cycles before the write. E15 starts 100 before the conflict.
    lo, hi = native_write - 100, conflict + 100
    old = [(r[0], r[2], r[3], r[5], r[6]) for r in events
           if lo <= int(r[0]) < hi and r[1] == 'B']
    baseline = read(archive/f'{h}_passive.txt')
    assert old == [r for r in records(baseline, 'RESOLVE') if lo <= int(r[0]) < hi]
    for kind in ('MARKER', 'APPLIED', 'REQUEST', 'Num', 'Elapsed'):
        assert records(baseline, kind) == records(e1, kind)
    first_regs = None
    fixed = None
    totals = {}
    initial = windows(baseline)
    call, = [j for j, (start, stop) in enumerate(initial, 1) if start < conflict < stop]
    print(f'g{h} native call {call}, dynamic branch 0x1718 serial {sid}, '
          f'{len(old)} overlapping E7/E15 resolutions matched')
    for mode in ('passive', 'correct', 'restore'):
        key = f'{h}_{mode}'
        trace = read(archive/(key+'.txt'))
        if raw:
            d = raw/key
            logs = read(d/'sim.log')
            assert [r for r in logs if r[0] in SELECTED] == trace, (key, 'extraction')
            assert records(logs, 'GATE') == [('0',)]
            assert records(logs, 'MDMODE') == [('0', 'PRESET', '-1', '-1', '-1', '-1')]
            assert numeric(logs, 'TAGSTATS') == [(0, 0, 0, 0)] and numeric(logs, 'ERASED') == [(0,)]
            digest = sha256((d/'code.hex').read_bytes()).hexdigest()
            assert digest == '0192901b44d34f1b6b7127f97070d758df2de82aed52b22ce7ce8990536dc069'
            regs = [int(s, 16) for s in (d/'reg.out.hex').read_text().split()]
            if first_regs is None:
                first_regs = regs
            assert len(regs) == 65 and regs == first_regs
            assert regs[32] == 0x1004 and regs[10] == 0x5059 and regs[26:28] == [24*0x5059, 24]
        corrected = int(mode != 'passive')
        assert records(trace, 'PROBE') == [('bits', str(h), 'reread', '0')]
        assert numeric(trace, 'CORRECT') == [(corrected,)]
        assert numeric(trace, 'SETTING') == [(threshold if mode == 'restore' else -1, 455, 0)]
        assert records(trace, 'Simulation') == [('result:', 'pc_goal')]
        assert counter(trace, 'Num of committed RISC-V-ops') == 5246265
        assert counter(trace, 'Num of committed micro-ops') == 5246265
        calls = windows(trace)
        assert calls[:call-1] == initial[:call-1] and calls[call-1][0] == initial[call-1][0]
        # Find the actual differing row independently of OVERRIDE and verify the full
        # pre-event sequence, including resolutions, marker positions and applied writes.
        fetch = records(trace, 'FETCH')
        item, = [r for r in fetch if r[2:4] == ('00001718', sid)]
        edge, lane = map(int, item[:2])
        assert conflict-100 <= edge < conflict and lane == 0
        assert item[4:7] == ('1022', '1', '2') and int(item[7]) == 1-corrected
        assert numeric(trace, 'OVERRIDE') == [(edge, lane, 1-corrected)]
        if corrected:
            before, old_row, new_row = divergence(baseline, trace)
            assert new_row == ('FETCH', *item) and old_row == (*new_row[:-1], '1')
        else:
            before = 0
        next_lane, = [r for r in fetch if r[:2] == (str(edge+1), '0')]
        assert next_lane[2] == ('00001720' if corrected else '00001820')
        # Ten physical history bits are retained even in six-bit index mode.
        history = ((int(item[4]) << 1) | int(item[7])) & 1023
        assert int(next_lane[4]) == history
        resolution, = [r for r in records(trace, 'RESOLVE') if r[1:3] == ('00001718', sid)]
        resolved = int(resolution[0])
        assert resolved > edge and resolution[3:] == (item[7], '0')
        if not corrected:
            assert resolved == conflict
        req, wr = numeric(trace, 'REQUEST'), numeric(trace, 'APPLIED')
        assert len(req) < 40 and len(set(e[0] for e in wr)) == len(wr)
        assert [(t, n, i) for t, n, i, force in wr if not force] == [
            x for x in req if mode != 'restore' or x[2] != 455]
        assert [e for e in wr if e[2] != 455] == [e for e in numeric(e1, 'APPLIED') if e[2] != 455]
        if corrected:
            assert not any(e[2] == 455 and e[0] <= native_write for e in req)
        target = [(t, n, flag) for t, n, ix, flag in wr if ix == 455]
        (target_time, target_retired, forced), = target
        current_call, = [i for i, (a, b) in enumerate(calls, 1) if a < target_time < b]
        if mode == 'correct':
            assert target_time > native_write and target_retired > threshold
            fixed = trace
        if mode == 'restore':
            (t, n, flag), = target
            assert flag == 1 and n in (threshold, threshold+1)
            assert not any(ix == 455 and tick < t for tick, _, ix in req)
            common, _, changed = divergence(fixed, trace)
            assert changed == ('APPLIED', str(t), str(n), '455', '1')
            print(f'  corrected vs restore agree for {common} behavior rows. '
                  f'First difference is injection at native write {t-native_write:+d} cycles, '
                  f'{n-threshold:+d} instructions.')
        else:
            assert all(f == 0 for t, n, i, f in wr)
        totals[mode] = counter(trace, 'Elapsed cycles')
        print(f'  {mode}: target prediction edge {edge}, used {item[7]}, following history {history}, '
              f'resolved {resolved}, 455 writes (edge, retired, forced) {target}, '
              f'call {current_call}, cycles {totals[mode]}, backend recoveries {counter(trace,"Num of branch prediction misses")}'
              + (f', prior matching behavior rows {before}' if corrected else ''))
    a, b, c = (totals[m] for m in ('passive', 'correct', 'restore'))
    print(f'  correction minus passive {b-a:+d} cycles, restoration minus correction {c-b:+d}, '
          f'restoration minus passive {c-a:+d}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path, nargs='?', default=ROOT/'e15')
    parser.add_argument('--raw', type=Path, help='optional directory of full run logs and register files')
    parser.add_argument('--history', type=int, choices=[6, 10], nargs='+', default=[6, 10])
    args = parser.parse_args()
    for bits in args.history:
        audit(bits, args.archive, args.raw)
    print('PASS', 'archive and raw extraction' if args.raw else 'archive invariants only')
