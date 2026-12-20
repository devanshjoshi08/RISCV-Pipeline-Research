"""Read E9 layout images and logs directly. Usage: verify_e9.py LAYOUT UNPADDED [--partial]."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
from statistics import geometric_mean
import subprocess

parser = ArgumentParser(description=__doc__)
parser.add_argument('layout', type=Path)
parser.add_argument('unmodified', type=Path)
parser.add_argument('--partial', action='store_true', help='Skip unfinished layouts')
args = parser.parse_args()
if not __debug__:
    raise RuntimeError('Run without Python -O')
programs = ('edn', 'matmult-int', 'statemate', 'sglib-combined', 'huffbench')
predictors = {0: 'pc', 6: 'g6', 10: 'g10', 99: 'tagged'}
modes = ('native', 'selective')


def read(path, key):
    with path.open() as stream:
        source = list(csv.DictReader(stream))
    result = {s[key]: s for s in source}
    assert len(source) == len(result), path
    return result


def symbols(path):
    data = subprocess.check_output(['riscv64-elf-nm', '-n', '-S', '--defined-only', path],
                                   text=True)
    text = {}
    for line in data.splitlines():
        fields = line.split()
        if len(fields) >= 3 and fields[-2] in ('T', 't'):
            assert fields[-1] not in text
            text[fields[-1]] = (int(fields[0], 16), int(fields[1], 16) if len(fields) == 4 else 0)
    return text


def registers(row):
    values = [int(s, 16) for s in row['x0_through_x31'].split()]
    assert len(values) == 32 and values[10] == int(row['a0'], 16) == 0x600d0001
    assert int(row['corrupt_a0'], 16) == 0
    return values


def check_image(pad, src, p, ref):
    key = (pad, p)
    base = baseline[p]
    text, shifted = initial[p], symbols(src/(p+'.elf'))
    assert set(text) == set(shifted), key
    assert text['_start'][0] == 0x1000 and text['_end'][0] == 0x1004
    boundary = sum(text['_load'])
    offsets = Counter()
    for name, (addr, length) in text.items():
        now, size = shifted[name]
        assert size == length, (key, name, 'size')
        offsets[now-addr] += 1
        assert now-addr == (pad if addr >= boundary else 0), (key, name, now-addr)
    body, = [name for name in text if name.split('.')[0] == 'benchmark_body']
    rom = (src/(p+'.rom')).read_bytes()
    assert len(rom) == 65536 and rom[boundary:boundary+pad] == bytes(pad)
    assert rom == (bytes(4096) + (src/(p+'.bin')).read_bytes()).ljust(65536, b'\0')
    code = (src/(p+'.hex')).read_bytes()
    assert rom == b''.join(bytes.fromhex(s)[::-1] for s in code.decode().splitlines())
    assert code != (args.unmodified/(p+'.hex')).read_bytes()
    assert (src/(p+'_driver.c')).read_bytes() == (args.unmodified/(p+'_driver.c')).read_bytes()
    regs = registers(ref)
    changes = {i: v - old for i, (old, v) in enumerate(zip(registers(base), regs)) if v != old}
    assert changes == ({11: pad} if p in ('sglib-combined', 'huffbench') else {}), (key, changes)
    for field in ('instructions', 'body_instructions', 'corrupt_symbol'):
        assert ref[field] == base[field], (key, field, ref[field], base[field])
    print(f'pad={pad:3d} {p:15s} body={text[body][0]:#06x}->{shifted[body][0]:#06x} '
          f'main={shifted["main"][0]:#06x} verify={shifted["verify_benchmark"][0]:#06x} '
          f'text symbols fixed={offsets[0]} shifted={offsets[pad]} '
          f'instructions={ref["instructions"]} body_instructions={ref["body_instructions"]} '
          f'GPR changes vs original={changes}')
    return code, regs + [0x1004] + [0]*32, int(ref['instructions'])


def check_case(directory, p, h, mode, image, summary, windows):
    code, expected, retired = image
    key = f'{p}_{h}_{mode}'
    d = directory/key
    assert (d/'code.hex').read_bytes() == code, key
    actual = [int(s, 16) for s in (d/'reg.out.hex').read_text().splitlines()]
    assert actual == expected, key
    log = (d/'sim.log').read_text()
    lines = log.splitlines()
    assert 'Simulation result: pc_goal' in lines and f'PROBE bits {min(h,10)} reread 0' in lines
    assert 'SETTING -1 455 0' in lines and 'MDMODE 0 PRESET -1 -1 -1 -1' in lines
    assert f'GATE {modes.index(mode)}' in lines and 'ERASED 0' in lines
    assert int(re.search(r'^TAGSTATS (\d+)', log, re.M)[1]) == (h == 99)
    def counter(label):
        return int(re.search('^'+re.escape(label)+r':\s*(\d+)', log, re.M)[1])
    assert counter('Num of committed RISC-V-ops') == retired, key
    cycles = counter('Elapsed cycles')
    r = summary[key]
    assert r['sha256'] == sha256(code).hexdigest() and int(r['cycles']) == cycles
    assert int(r['instructions']) == retired and r['memory'] == mode and r['predictor'] == predictors[h]
    markers = re.findall(r'^MARKER (\w+) (\d+) (\d+)', log, re.M)
    assert [int(m[0], 16) for m in markers] == [0x1008, 0x100c]
    a, b = (int(m[1]) for m in markers)
    assert [int(windows[key][k]) for k in ('start', 'finish', 'cycles')] == [a, b, b-a]
    requests = [tuple(map(int, s.split()[1:])) for s in lines if s.startswith('REQUEST ')]
    writes = [tuple(map(int, s.split()[1:])) for s in lines if s.startswith('APPLIED ')]
    meets = [tuple(map(int, s.split()[1:])) for s in lines if s.startswith('INTERSECT ')]
    assert len(requests) < 40, (key, 'truncated request log')
    blocked = set()
    for tick, index, slot, head, tail, full, skip in meets:
        assert (tick, index) in {(c, i) for c, n, i in requests}
        inside = (head <= slot < tail) if head <= tail else (slot >= head or slot < tail)
        assert skip == int(mode == 'selective' and (inside or full))
        if skip:
            blocked.add(tick)
    assert len(blocked) == int(r['skips']) and len(meets) == int(r['intersections'])
    assert writes == [(c, n, i, 0) for c, n, i in requests if c not in blocked], key
    return cycles, len(blocked)


baseline = read(args.unmodified/'reference.csv', 'program')
assert set(baseline) == set(programs)
initial = {p: symbols(args.unmodified/(p+'.elf')) for p in programs}
ratios = {p: [] for p in programs}
checked = 0
for pad in (4, 64, 256):
    src, logs = args.layout/f'pad{pad}', args.layout/f'cases{pad}'
    if args.partial and not (logs/'calls.csv').exists():
        print(f'pad={pad} pending')
        continue
    refs = read(src/'reference.csv', 'program')
    assert set(refs) == set(programs)
    assert (src/'suite.tgz').read_bytes() == (args.unmodified/'suite.tgz').read_bytes()
    records, windows = read(logs/'summary.csv', 'id'), read(logs/'calls.csv', 'id')
    assert len(records) == len(windows) == 35
    for p in programs:
        image = check_image(pad, src, p, refs[p])
        data = {(h, m): check_case(logs, p, h, m, image, records, windows)
                for h in predictors for m in modes if h or m == 'native'}
        checked += len(data)
        fastest = min(data[h, 'native'][0] for h in predictors)
        for h in (6, 10, 99):
            native = data[h, 'native'][0]
            selective, count = data[h, 'selective']
            assert count or selective == native
            ratios[p].append((h, selective/native, selective/fastest))
        print('  PASS 7 runs, PC-only', data[0, 'native'][0], 'best native', fastest,
              'selective minus native cycles (g6, g10, tagged)',
              *(data[h, 'selective'][0]-data[h, 'native'][0] for h in (6, 10, 99)))
print('Verified', checked, 'runs against per-image Unicorn references and both CSVs')
for p, data in ratios.items():
    if data:
        print(p, 'geometric mean cycle changes over completed padded layouts',
              *(f'{predictors[h]}={geometric_mean(x[1] for x in data if x[0]==h)-1:+.5%}'
                for h in (6, 10, 99)))
for idx, label in [(1, 'matched native'), (2, 'best native')]:
    comparisons = [r[idx] for group in ratios.values() for r in group]
    print('Selective wins/ties/losses against', label, sum(x < 1 for x in comparisons),
          sum(x == 1 for x in comparisons), sum(x > 1 for x in comparisons))
