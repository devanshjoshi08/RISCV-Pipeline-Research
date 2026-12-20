"""Audit a completed history-probe directory, reading the files without rebuilding RSD."""
import csv
import hashlib
import itertools
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import unicorn as uc
from unicorn import riscv_const as rv

PRE = Path(__file__).resolve().parent.parent / 'preliminary'
PROGRAMS = ('branch_heavy', 'compute_heavy', 'sort')
MODES = {
    'first': None, 'frozen': (), 'pin455_': (455,), 'pin512_': (512,),
    'combo0_': (512, 452), 'combo1_': (512, 452, 455)
}
LOADS = {452: 0x1710, 455: 0x171c, 512: 0x1800}


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def compare_csv(directory, saved, name, records):
    for source in (directory / name, saved / name):
        with source.open(newline='') as stream:
            reader = csv.DictReader(stream)
            observed = list(reader)
        check(set(reader.fieldnames) == set(records[0]), source)
        def as_rows(rows):
            return Counter(tuple(str(r[k]) for k in reader.fieldnames) for r in rows)
        check(as_rows(observed) == as_rows(records), f'Summary disagrees with raw data in {source}')


@lru_cache(maxsize=None)
def reference(rom):
    """Count straight-line RV32 blocks independently of the RTL and the per-op probe."""
    cpu = uc.Uc(uc.UC_ARCH_RISCV, uc.UC_MODE_RISCV32)
    cpu.mem_map(0, 65536)
    cpu.mem_map(0x80000000, 262144)
    cpu.mem_write(0, rom)
    retired = 0
    markers = []
    answers = []
    load_count = Counter()
    first = {}

    def block(machine, addr, size, user):
        nonlocal retired
        if addr == 0x1004:
            # Count the terminal jump once. It branches to itself without changing a GPR.
            retired += 1
            machine.emu_stop()
            return
        if addr in (0x1008, 0x100c):
            markers.append((addr, retired + 1))
            if addr == 0x100c:
                answers.append(machine.reg_read(rv.UC_RISCV_REG_A0))
        if addr <= 0x1800 and addr + size > 0x1710:
            for pc in LOADS.values():
                if addr <= pc < addr + size:
                    load_count[pc] += 1
                    first.setdefault(pc, retired + (pc - addr) // 4 + 1)
        retired += size // 4
        if retired > 8_000_000 or size % 4:
            raise ValueError('Unexpected block or overrun')

    cpu.hook_add(uc.UC_HOOK_BLOCK, block)
    cpu.emu_start(0x1000, 0)
    regs = [cpu.reg_read(getattr(rv, f'UC_RISCV_REG_X{i}')) for i in range(32)]
    check(cpu.reg_read(rv.UC_RISCV_REG_PC) == 0x1004, 'Bad exit')
    return retired, markers, answers, regs, load_count, first


def parse(path, rom, calls, history, reread, expected):
    code = (path / 'code.hex').read_bytes()
    raw = b''.join(bytes.fromhex(line.decode())[::-1] for line in code.splitlines())
    check(len(raw) == 65536 and raw == rom, path / 'code.hex')
    text = (path / 'sim.log').read_text()
    def one(pattern):
        items = re.findall('^' + pattern + '$', text, flags=re.MULTILINE)
        check(len(items) == 1, (path, pattern, len(items)))
        return items[0]
    one(f'PROBE bits {history} reread {reread}')
    one('Simulation result: pc_goal')
    def counter(label):
        return int(one(re.escape(label) + r':\s+([0-9]+)'))
    cycles = counter('Elapsed cycles')
    n = counter('Num of committed RISC-V-ops')
    regs = [int(s, 16) for s in (path / 'reg.out.hex').read_text().splitlines()]
    nref, markers, answers, ref_regs, *_ = reference(rom)
    check(nref == n == counter('Num of committed micro-ops'), (path, nref, n))
    check(regs[:33] == ref_regs + [0x1004], (path, 'GPR or goal mismatch'))
    check(answers == [expected] * calls and regs[10] == expected, (path, 'checksum'))
    if calls > 1:
        check(regs[26:28] == [(calls * expected) % (1 << 32), calls], (path, 'wrapper'))
    marks = [(int(a, 16), int(t), int(k)) for a, t, k in
             re.findall(r'^MARKER (\w+) (\d+) (\d+)$', text, re.M)]
    check(len(marks) == 2 * calls and [(pc, k) for pc, t, k in marks] == markers, path)
    times = [0] + [t for pc, t, k in marks] + [cycles]
    check(all(b > a for a, b in zip(times, times[1:])), (path, 'marker sequence'))
    windows = [dict(iteration=i, start=a[1], end=b[1], cycles=b[1]-a[1],
                    instructions=b[2]-a[2])
               for i, (a, b) in enumerate(zip(marks[::2], marks[1::2]), 1)]
    wr, diff, cross, q = map(int, one(r'UPDATES (\d+) DIFF (\d+) CROSS (\d+) QUEUED (\d+)'))
    check(0 <= cross <= diff <= wr and 0 <= q <= wr, path)
    row = dict(cycles=cycles, instructions=n, writes=wr, value_diff=diff,
               threshold_diff=cross, queued=q, hex_sha256=hashlib.sha256(code).hexdigest())
    counters = dict(branch_recoveries=counter('Num of branch prediction misses'),
                    decode_flushes=counter('Num of branch prediction misses detected on decode'),
                    memory_recoveries=counter('Num of memory dependency prediction misses'))
    return row, windows, counters, text


def audit(root):
    with (PRE / 'inputs/pilot.csv').open() as stream:
        pilot = {(r['program'], 10 if r['variant'] == 'stock10' else 6): r for r in csv.DictReader(stream)}
    baseline = {}
    for reps in (8, 24):
        d = root / f'r{reps}'
        runs, windows = [], []
        for p, n, h, r in itertools.product(PROGRAMS, (1, reps), (6, 10), (0, 1)):
            img = (d / f'{p}_{n}.rom').read_bytes()
            orig = (PRE / 'inputs' / (p + '.rom')).read_bytes()
            if n == 1:
                check(img == orig, p)
            else:
                for a, b in ((0, 0x1010), (0x1014, 0x1c00), (0x1c14, 65536)):
                    check(img[a:b] == orig[a:b], (p, a))
            prior = pilot[p, h]
            row, wins, counts, _ = parse(d/f'{p}_{n}_{h}_{r}', img, n, h, r, int(prior['host_expected'], 16))
            if n == 1 and r == 0:
                check(row['hex_sha256'] == prior['sha256'] and
                      (row['cycles'], row['instructions'], counts['branch_recoveries'], counts['decode_flushes'])
                      == tuple(int(prior[k]) for k in ('cycles', 'instructions', 'branch_miss', 'decode_miss')), p)
            key = dict(program=p, calls=n, history=h, reread=r)
            runs.append({**key, **row})
            windows.extend({**key, **{k: v for k, v in w.items() if k not in ('start', 'end')}} for w in wins)
            if p == 'sort' and n == 24 and r == 0:
                baseline[h] = row, wins, counts
        compare_csv(d, PRE/d.name, 'runs.csv', runs)
        compare_csv(d, PRE/d.name, 'windows.csv', windows)
        print(f'{d.name} passed {len(runs)} runs and {len(windows)} call windows')
    print(f'Unicorn {uc.__version__} checked {reference.cache_info().currsize} unique images')
    img = (root/'r24/sort_24.rom').read_bytes()
    conf = (root/'src/Processor/Src/Config/MicroArchConf.sv').read_text()
    for k, v in dict(MDT_ENTRY_NUM=1024, COMMIT_WIDTH=2, ACTIVE_LIST_ENTRY_NUM=64).items():
        check(re.search(rf'localparam CONF_{k} = {v};', conf), k)
    for index, pc in LOADS.items():
        nonzero = [a for a in range(4 * index, len(img), 4096) if any(img[a:a+4])]
        check(nonzero == [pc] and (img[pc] & 127) == 3, (index, nonzero))
        print(f'MDT {index} sole nonzero aligned ROM word at {pc:#x}, {reference(img)[4][pc]} architectural executions, first ordinal {reference(img)[5][pc]}')
    d = root/'md'
    runs, windows, totals, adaptive = [], [], {}, {}
    for mode, indices in MODES.items():
        name = 'adaptive' if indices is None else 'fixed-' + ('_'.join(map(str, indices)) or 'empty')
        for h in (10, 6):
            path = d / f'md{mode}{h}'
            row, wins, counts, text = parse(path, img, 24, h, 0, int(pilot['sort', h]['host_expected'], 16))
            selected = [line for line in text.splitlines() if line.startswith((
                'PROBE ', 'MDMODE ', 'MARKER ', 'MD_EVENT ', 'PC reached ', 'Num of ',
                'Elapsed cycles: ', 'Simulation result: ', 'UPDATES '))]
            check(selected == (PRE/'evidence'/(path.name + '.txt')).read_text().splitlines(), path)
            preset = list(indices or ())
            preset += [-1] * (4 - len(preset))
            config = f'MDMODE {int(indices is not None)} PRESET ' + ' '.join(map(str, preset))
            check([s for s in text.splitlines() if s.startswith('MDMODE')] == [config], path)
            events = [(int(i), int(t)) for t, i in re.findall(r'^MD_EVENT (\d+) index (\d+)$', text, re.M)]
            check(len(events) < 20, (path, 'possible truncation'))
            accepted = ''
            if indices is None:
                check((row, wins, counts) == baseline[h], (path, 'adaptive mismatch'))
                adaptive[h] = wins
                first512, = [t + 1 for idx, t in events if idx == 512]
                gap = int(re.search(r'Max consecutive no-commit cycles:\s*(\d+)', text).group(1))
                end_ordinal = reference(img)[1][1][1]
                tail = end_ordinal - reference(img)[5][0x1800]
                remaining = wins[0]['end'] - first512
                # Under precise retirement, 64 in flight + tail instructions + endpoint slack.
                bound = (64 + tail + 1) * (gap + 1)
                print(f'h{h} MDT 512 to first fence: {remaining} cycles, in-window bound {bound} '
                      f'given {tail} tail instructions, max no-commit {gap}')
                accepted = ' '.join(f'{idx}@{t}' for idx, t in events)
                for idx, t in events:
                    # mdCycle is zero-based; the testbench increments elapsedCycles before printing.
                    w, = (w for w in wins if w['start'] <= t + 1 < w['end'])
                    print(f'h{h} MDT {idx} raw {t}, monitor {t+1}, call {w["iteration"]}, offset {t+1-w["start"]}')
            key = dict(memory=name, history=h)
            runs.append(dict(**key, cycles=row['cycles'], instructions=row['instructions'],
                             **counts, training_events=accepted))
            windows.extend({**key, **{k: v for k, v in w.items() if k != 'instructions'}} for w in wins)
            totals[mode, h] = row['cycles']
        lo, hi = totals[mode, 6], totals[mode, 10]
        print(f'{name}: h6={lo}, h10={hi}, delta={lo-hi:+}, {(lo-hi)/hi:+.4%}')
    compare_csv(d, PRE, 'memory.csv', runs)
    compare_csv(d, PRE, 'memory-windows.csv', windows)
    for h in (10, 6):
        bare = totals['pin455_', h] - totals['frozen', h]
        joint = totals['combo1_', h] - totals['combo0_', h]
        print(f'h{h} adding 455 alone {bare:+}, atop 512 and 452 {joint:+}, interaction {joint-bare:+}')
    delta = totals['first', 6] - totals['first', 10]
    for a, b in ((1, 7), (8, 11), (12, 24)):
        group = sum(w['cycles'] for w in adaptive[6][a-1:b]) - sum(w['cycles'] for w in adaptive[10][a-1:b])
        delta -= group
        print(f'Adaptive h6 - h10, calls {a}-{b}: {group:+}')
    print(f'Outside call windows: {delta:+}')
    print(f'md passed {len(runs)} runs and {len(windows)} call windows')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B verify_repro.py /path/to/history-probe.XXXXXXXX')
    audit(Path(sys.argv[1]).resolve())
