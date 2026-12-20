"""Check archived images against an unmodified RSD simulation, sequentially."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys

REV = '3ac575a1b997d826173ef9e7c890a5a1a1a94f32'


def read(path):
    with path.open() as f:
        return {row['program']: row for row in csv.DictReader(f)}


def run(proc, batch, dest):
    # Accept the -Wno-fatal / tracing adjustment in the pilot's build makefile only.
    assert sp.check_output(['git', 'rev-parse', 'HEAD'], text=True, cwd=proc).strip() == REV
    changed = sp.check_output(['git', 'diff', '--name-only', 'HEAD'], text=True, cwd=proc)
    assert set(changed.splitlines()) <= {'Processor/Src/Makefiles/Verilator.inc.mk'}, changed
    exe = proc/'Project/Verilator/obj_dir/VTestMain'
    assert exe.is_file()
    refs, branches = read(batch/'reference.csv'), read(batch/'branches.csv')
    assert refs.keys() == branches.keys() and refs
    dest.mkdir(exist_ok=False)
    fields = 'program status instructions cycles a0 registers pc sha256 error'.split()
    with (dest/'stock.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        failures = []
        for name, r in refs.items():
            path = dest/name
            path.mkdir()
            row = dict(program=name, status='FAIL')
            try:
                shutil.copyfile(batch/(name+'.hex'), path/'code.hex')
                row['sha256'] = sha256((path/'code.hex').read_bytes()).hexdigest()
                assert row['sha256'] == branches[name]['sha256']
                with (path/'sim.log').open('w') as log:
                    sp.run([exe, f'+TEST_CODE={path}', '+MAX_TEST_CYCLES=15000000',
                            '+MAX_NO_COMMIT_CYCLES=5000', '+ENABLE_PC_GOAL=1'], cwd=path,
                           stdout=log, stderr=sp.STDOUT, check=True, timeout=480)
                log = (path/'sim.log').read_text()
                assert 'Simulation result: pc_goal' in log, 'No PC goal'
                for field, label in [('cycles', 'Elapsed cycles'), ('instructions', 'Num of committed RISC-V-ops')]:
                    row[field] = int(re.search(re.escape(label)+r':\s*(\d+)', log)[1])
                regs = [int(x, 16) for x in (path/'reg.out.hex').read_text().splitlines()]
                expected = [int(x, 16) for x in r['x0_through_x31'].split()]
                assert len(expected) == 32
                row.update(a0=f'{regs[10]:08x}', pc=f'{regs[32]:08x}',
                           registers=sum(x==y for x,y in zip(regs, expected)))
                assert regs[:33] == expected + [0x1004], 'GPR or PC mismatch'
                assert regs[10] == 0x600d0001 and int(r['corrupt_a0'],16) == 0, 'verifier status'
                assert row['instructions'] == int(r['instructions']) == int(branches[name]['instructions']), 'count mismatch'
                row['status'] = 'PASS'
            except Exception as exc:
                row['error'] = repr(exc)
                failures.append(name)
            print(row, flush=True)
            writer.writerow(row)
            f.flush()
    if failures:
        raise SystemExit('Failed: ' + ', '.join(failures))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without Python -O')
    run(*(Path(p).resolve() for p in sys.argv[1:]))
