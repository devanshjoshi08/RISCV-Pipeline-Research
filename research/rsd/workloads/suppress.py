"""Single-entry huffbench controls using E1's diagnostic training gate."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('processor', type=Path)
parser.add_argument('work', type=Path)
parser.add_argument('--read-existing', action='store_true')
args = parser.parse_args()
if not __debug__:
    raise RuntimeError('Run without Python -O to enable all checks')
proc, work = args.processor.resolve(), args.work.resolve()
out = work/'suppress'
out.mkdir(exist_ok=True)
code = (work/'huffbench.hex').read_bytes()
digest = hashlib.sha256(code).hexdigest()
with (work/'runs.csv').open() as data:
    baseline = {int(row['history']): row for row in csv.DictReader(data)
                if row['program'] == 'huffbench' and row['memory'] == 'adaptive'}
assert set(baseline) == {6, 10}
assert all(r['status'] == 'PASS' and r['hex_sha256'] == digest for r in baseline.values())
with (work/'reference.csv').open() as data:
    reference = next(r for r in csv.DictReader(data) if r['program'] == 'huffbench')
expected = [int(s, 16) for s in reference['x0_through_x31'].split()] + [0x1004]
assert len(expected) == 33 and expected[10] == 0x600d0001

jobs = [(history, target) for target in (None, 581, 424) for history in (10, 6)]
for history, target in jobs:
    d = out/f'h{history}_{target or "native"}'
    d.mkdir(exist_ok=True)
    if args.read_existing:
        continue
    (d/'code.hex').write_bytes(code)
    (d/'reg.out.hex').unlink(missing_ok=True)
    with (d/'sim.log').open('w') as stream:
        subprocess.run([proc/'Project/Verilator/obj_dir/VTestMain', f'+TEST_CODE={d}',
                        f'+HBITS={history}', '+REREAD=0', '+TAGGED=0', '+FIXEDMD=0',
                        '+AM=-1', '+BM=-1', '+CM=-1', '+DM=-1', '+SWEEP=0',
                        f'+FOCUS={target or 581}', f'+FORCEAT={0 if target else -1}',
                        '+MAX_TEST_CYCLES=8000000', '+MAX_NO_COMMIT_CYCLES=5000',
                        '+ENABLE_PC_GOAL=1'], cwd=proc/'Src', stdout=stream,
                       stderr=subprocess.STDOUT, check=True)
    print('Simulation finished', d.name, flush=True)

labels = dict(cycles='Elapsed cycles', instructions='Num of committed RISC-V-ops',
              branch_recoveries='Num of branch prediction misses',
              decode_flushes='Num of branch prediction misses detected on decode',
              memory_recoveries='Num of memory dependency prediction misses',
              forwarding_misses='Num of store-load-forwarding misses',
              i_misses='Num of I$ misses', d_load_misses='Num of D$ load misses',
              d_store_misses='Num of D$ store misses')
rows, evidence = [], []
for history, target in jobs:
    d = out/f'h{history}_{target or "native"}'
    assert (d/'code.hex').read_bytes() == code
    log = (d/'sim.log').read_text()
    assert f'PROBE bits {history} reread 0' in log and 'TAGSTATS 0 ' in log
    assert 'MDMODE 0 PRESET -1 -1 -1 -1' in log and 'ERASED 0' in log
    assert f'SETTING {0 if target else -1} {target or 581} 0' in log
    assert 'Simulation result: pc_goal' in log
    regs = [int(s, 16) for s in (d/'reg.out.hex').read_text().splitlines()]
    assert regs[:33] == expected
    counters = {column: int(re.search(re.escape(label)+r':\s*(\d+)', log)[1])
                for column, label in labels.items()}
    assert counters['instructions'] == int(reference['instructions'])
    requests = [tuple(map(int, m)) for m in re.findall(r'REQUEST (\d+) (\d+) (\d+)', log)]
    applied = [tuple(map(int, m)) for m in re.findall(r'APPLIED (\d+) (\d+) (\d+) (\d+)', log)]
    assert 0 < len(requests) < 40, 'Check for truncation of E1 training log'
    eligible = [(c, n, i, 0) for c, n, i in requests if i != target]
    assert eligible == applied, d.name
    if not target:
        assert all(v == int(baseline[history][k]) for k, v in counters.items())
        assert ' '.join(f'{i}@{c-1}' for c, n, i in requests) == baseline[history]['md_requests']
    delta = counters['cycles'] - int(baseline[history]['cycles'])
    row = dict(history=history, suppress=target or 'none', status='PASS', **counters,
               delta_cycles=delta, requests=len(requests), suppressed=len(requests)-len(applied),
               writes=' '.join(f'{i}@{c}' for c, n, i, injected in applied), hex_sha256=digest)
    rows.append(row)
    evidence.append(d.name)
    evidence.extend(s for s in log.splitlines() if s.startswith(
        ('PROBE ', 'SETTING ', 'MDMODE ', 'MARKER ', 'REQUEST ', 'APPLIED ', 'Num of ',
         'Elapsed cycles:', 'Simulation result:', 'ERASED ', 'TAGSTATS ')))
    evidence.append('GPRs and PC ' + ' '.join(f'{x:08x}' for x in regs[:33]) + '\n')
    print(d.name, 'PASS', counters['cycles'], delta, 'suppressed', row['suppressed'])
with (out/'suppress.csv').open('w', newline='') as result:
    writer = csv.DictWriter(result, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
(out/'suppress.txt').write_text('\n'.join(evidence))
