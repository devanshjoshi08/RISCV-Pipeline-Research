"""Independently check the four E1 timing policies using completed simulator logs."""
from pathlib import Path
from bisect import bisect_left
from collections import defaultdict
import csv
import re
import sys

from verify_repro import PRE, LOADS, check, compare_csv, parse, reference, uc, rv


def neighbourhoods(rom, requests):
    """Find architectural same-address candidates, without guessing which ones the RTL issued."""
    cpu = uc.Uc(uc.UC_ARCH_RISCV, uc.UC_MODE_RISCV32)
    cpu.mem_map(0, 65536)
    cpu.mem_map(0x80000000, 262144)
    cpu.mem_write(0, rom)
    retired = 0
    first, origin = 0, 0
    positions = sorted({n for _, n, _ in requests})
    check(all(y-x > 128 for x, y in zip(positions, positions[1:])), 'Overlapping event windows')
    accesses = defaultdict(list)
    near = []

    def on_block(machine, addr, size, user):
        nonlocal retired, first, origin, near
        if addr == 0x1004:
            machine.emu_stop()
            return
        first, origin = retired + 1, addr
        retired += size // 4
        # Up to 64 in flight. Allow two recently retired operations at the lower edge.
        idx = bisect_left(positions, first-64)
        near = positions[idx:idx+1] if idx < len(positions) and positions[idx] <= retired+2 else []

    def on_access(machine, kind, addr, size, value, user):
        if not near:
            return
        pc = machine.reg_read(rv.UC_RISCV_REG_PC)
        ordinal = first + (pc - origin) // 4
        for n in near:
            if n-2 <= ordinal <= n+64:
                accesses[n].append((ordinal, pc, addr, kind == uc.UC_MEM_WRITE))

    cpu.hook_add(uc.UC_HOOK_BLOCK, on_block)
    cpu.hook_add(uc.UC_HOOK_MEM_READ | uc.UC_HOOK_MEM_WRITE, on_access)
    cpu.emu_start(0x1000, 0)
    check(retired + 1 == reference(rom)[0], 'Memory traversal')
    for h, n, index in requests:
        candidates = [(i-n, pc, a) for i, pc, a, store in accesses[n] if not store and pc == LOADS[index]]
        matches = [(i-n, pc, j, addr) for j, _, addr in candidates
                   for i, pc, a, store in accesses[n] if store and i-n < j and a == addr]
        pairs = ', '.join(f'{pc:#x}@{i:+} to load@{j:+} ({addr:#x})' for i, pc, j, addr in matches)
        print(f'h{h} MDT {index} after {n:,} retirements: {len(candidates)} candidate loads, '
              f'{len(matches)} same-address pairs' + (f' including {pairs}' if pairs else ''))


def audit(root, e1):
    saved = PRE.parent / 'experiments' / 'E1'
    rom = (root/'r24/sort_24.rom').read_bytes()
    positions = reference(rom)[1][::2]
    threshold = {'native': -1, 'suppress': 0, 'at8': positions[7][1], 'at12': positions[11][1]}
    with (PRE/'inputs/pilot.csv').open() as f:
        expected = int(next(x for x in csv.DictReader(f) if x['program'] == 'sort')['host_expected'], 16)
    results, intervals, native = [], [], []
    cycles, windows, other = {}, {}, {}
    for h in (6, 10):
        baseline = parse(root/'md'/f'mdfirst{h}', rom, 24, h, 0, expected)
        for mode, target in threshold.items():
            name = f'sort_{h}_{mode}'
            row, wins, counts, log = parse(e1/name, rom, 24, h, 0, expected)
            for prefix, full in [('SETTING', f'SETTING {target} 455 0'),
                                 ('MDMODE', 'MDMODE 0 PRESET -1 -1 -1 -1'),
                                 ('ERASED', 'ERASED 0'), ('TAGSTATS', 'TAGSTATS 0 0 0 0')]:
                check([s for s in log.splitlines() if s.startswith(prefix)] == [full], (name, prefix))
            def events(prefix):
                return [tuple(map(int, l.split()[1:])) for l in log.splitlines() if l.startswith(prefix + ' ')]
            excerpt = [l for l in log.splitlines() if l.startswith(('PROBE', 'SETTING', 'TAGSTATS',
                       'REQUEST', 'APPLIED', 'MARKER', 'Num of', 'Simulation result', 'ERASED', 'Elapsed cycles'))]
            for directory in (e1, saved):
                check(excerpt == (directory/f'{name}.txt').read_text().splitlines(), name)
            req, writes = events('REQUEST'), events('APPLIED')
            check(len(req) < 20 and [(c-1, i) for c, n, i in req] ==
                  [(int(c), int(i)) for c, i in re.findall(r'^MD_EVENT (\d+) index (\d+)$', log, re.M)], name)
            active = [(c, n, i) for c, n, i in req if i != 455 or mode == 'native']
            check(active == [(c, n, i) for c, n, i, forced in writes if not forced], name)
            check(len(set(c for c, *_ in writes)) == len(writes), (name, 'write conflict'))
            other_writes = [w for w in active if w[2] != 455]
            check(other.setdefault(h, other_writes) == other_writes, (name, 'other writes'))
            forced = [(c, n, i) for c, n, i, flag in writes if flag]
            injected = ''
            if target > 0:
                c, injected, i = forced[0]
                marker = wins[int(mode[2:])-1]['start']
                check(len(forced) == 1 and i == 455 and c == marker+1 and
                      injected in (target, target+1), (name, forced))
            else:
                check(not forced, name)
            if mode == 'native':
                check((row, wins, counts) == baseline[:3], (name, 'R0 native'))
                check([(int(c)+1, int(i)) for c, i in re.findall(r'^MD_EVENT (\d+) index (\d+)$',
                                                                  baseline[3], re.M)] ==
                      [(c, i) for c, n, i in req], (name, 'R0 events'))
                native.extend((h, n, i) for c, n, i in req)
            cycles[h, mode] = row['cycles']
            windows[h, mode] = wins
            print(f'{name:<16} {row["cycles"]:,} cycles, {counts["branch_recoveries"]:,} branch recoveries, '
                  f'455 requests={sum(i == 455 for _, _, i in req)}, '
                  f'writes={sum(i == 455 for _, _, i, _ in writes)}, forced={forced or "none"}')
            intervals += [dict(id=name, iteration=w['iteration'], start=w['start'],
                               finish=w['end'], cycles=w['cycles']) for w in wins]
            results.append(dict(id=name, program='sort', predictor=f'g{h}', memory=mode,
                                cycles=row['cycles'], instructions=row['instructions'], **counts,
                                first_writes=' '.join(f'{i}@{c}' for c, n, i, flag in writes),
                                injected_at=injected, erases=0, tag_train=0, tag_hits=0,
                                tag_alloc=0, sha256=row['hex_sha256']))
    for filename, rows in [('summary.csv', results), ('calls.csv', intervals)]:
        compare_csv(e1, saved, filename, rows)
    for h in (6, 10):
        for mode, k in [('at8', 8), ('at12', 12)]:
            check(windows[h, mode][:k-1] == windows[h, 'suppress'][:k-1] and
                  windows[h, mode][k-1]['start'] == windows[h, 'suppress'][k-1]['start'], (h, mode))
        contrast = cycles[h,'at8'] - cycles[h,'at12']
        around = sum(w['cycles'] for w in windows[h,'at8'][7:11]) - sum(w['cycles'] for w in windows[h,'at12'][7:11])
        print(f'h{h} at8 minus at12: {contrast:+,} cycles, calls 8-11 {around:+,}, elsewhere {contrast-around:+,}')
    for a, b in [(m, m) for m in threshold] + [('at8', 'at12'), ('at12', 'at8')]:
        x, y = cycles[6, a], cycles[10, b]
        print(f'h6 {a} minus h10 {b}: {x-y:+,} cycles ({(x-y)/y:+.4%})')
    print(f'Summary matched {len(results)} runs and {len(intervals)} windows')
    neighbourhoods(rom, native)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python3 -B verify_e1.py REPRO_DIR E1_DIR')
    audit(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
