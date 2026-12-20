"""Run a paired Embench-IoT subset on the diagnostic build of RSD."""
import argparse
import concurrent.futures
import csv
import hashlib
from pathlib import Path
import re
import subprocess as sp
import tarfile

import unicorn as u
from unicorn import riscv_const as rv

REV = '09c2ed8c3b7008c95d08b038de4a3f6dc103ed70'
SHA = '715bd9f368564cebb2694c555d35d58028fe0293ac7635a2528863fde57f0480'
PROGRAMS = {
    'edn': ('libedn.c', 6),
    'matmult-int': ('matmult-int.c', 3),
    'statemate': ('libstatemate.c', 180),
    'sglib-combined': ('combined.c', 2),
    'huffbench': ('libhuffbench.c', 1),
}
FLAGS = ['-O2', '-fwrapv', '-ffreestanding', '-fno-builtin', '-nostdlib',
         '-fno-stack-protector', '-mstrict-align', '-mabi=ilp32',
         '-march=rv32ima_zicsr_zifencei', '-DGLOBAL_SCALE_FACTOR=1', '-I.']
HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('processor', type=Path)
parser.add_argument('work', type=Path)
parser.add_argument('--prepare', action='store_true', help='Stop after Unicorn verification')
parser.add_argument('--pad', type=int, choices=(0,4,64,256), default=0)
args = parser.parse_args()
proc, work = args.processor.resolve(), args.work.resolve()
work.mkdir(parents=True, exist_ok=True)
test = proc/'Src/Verification/TestCode'
if not __debug__:
    raise RuntimeError('Run without Python -O to enable all checks')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cmd(*words):
    sp.run(words, cwd=work, check=True)


def prepare():
    archive = work/'suite.tgz'
    if not archive.exists():
        cmd('curl', '-fLsS', '--retry', '3', '-o', archive,
            f'https://codeload.github.com/embench/embench-iot/tar.gz/{REV}')
    assert sha(archive.read_bytes()) == SHA
    sources = ['support/beebsc.c', 'support/support.h', 'support/beebsc.h',
               'src/sglib-combined/sglib.h']
    sources.extend(f'src/{p}/{f}' for p, (f, _) in PROGRAMS.items())
    with tarfile.open(archive) as suite:
        for path in sources:
            data = suite.extractfile(f'embench-iot-{REV}/{path}').read()
            (work/Path(path).name).write_bytes(data)
    (work/'string.h').write_text("""#include <stddef.h>
void *memset(void *, int, size_t);
void *memcpy(void *, const void *, size_t);
int memcmp(const void *, const void *, size_t);
""")
    for path in ['stdio.h', 'stdlib.h', 'math.h', 'assert.h']:
        (work/path).write_text('/* No declarations needed in these tests. */\n')
    cmd('riscv64-elf-gcc', *FLAGS, '-c', '-x', 'assembler-with-cpp',
        test/'rsd-crt.s', '-o', 'start.o')
    cmd('riscv64-elf-gcc', *FLAGS, '-c', test/'rsd-loader.c', '-o', 'loader.o')
    cmd('riscv64-elf-gcc', *FLAGS, '-c', HERE/'runtime.c', 'beebsc.c')
    padding = []
    if args.pad:
        (work/'gap.s').write_text(f'.text\n.space {args.pad},0\n')
        cmd('riscv64-elf-gcc', *FLAGS, '-c', 'gap.s', '-o', 'gap.o')
        padding = ['gap.o']
    for name, (source, repeats) in PROGRAMS.items():
        driver = work/(name + '_driver.c')
        driver.write_text(f"""#include "{source}"
int main(void) {{
    initialise_benchmark();
    int result = benchmark_body(1, {repeats});
    return verify_benchmark(result) == 1 ? 0x600d0001 : 0;
}}
""")
        cmd('riscv64-elf-gcc', *FLAGS, 'start.o', 'loader.o', *padding, driver, 'runtime.o',
            'beebsc.o', '-L', test, '-T', test/'rsd-ld.script', '-o', name+'.elf')
        cmd('riscv64-elf-objcopy', '-O', 'binary', '-j', '.text*', '-j', '.rodata*',
            '-j', '.srodata*', '-j', '.data*', '-j', '.sdata*', name+'.elf', name+'.bin')
        rom = bytes(4096) + (work/(name+'.bin')).read_bytes()
        assert len(rom) <= 65536
        (work/(name+'.rom')).write_bytes(rom.ljust(65536, b'\0'))
        cmd('python3', proc/'Tools/TestDriver/BinaryToHex.py', name+'.rom', name+'.hex', '65536')


OUTPUTS = {'edn': 'output', 'huffbench': 'test_data', 'matmult-int': 'ResultArray',
           'sglib-combined': 'array2', 'statemate': 'Bitlist'}


def emulate(name, corrupt=False):
    cpu = u.Uc(u.UC_ARCH_RISCV, u.UC_MODE_RISCV32)
    cpu.mem_map(0, 65536)
    cpu.mem_map(0x80000000, 0x40000)
    cpu.mem_write(0, (work/(name+'.rom')).read_bytes())
    n = exits = 0
    checks, boundaries = [], []
    symbols = sp.check_output(['riscv64-elf-nm', work/(name+'.elf')], text=True)
    entry = int(re.search(r'^([0-9a-f]+) [Tt] benchmark_body\b', symbols, re.M)[1], 16)
    target = int(re.search(r'^([0-9a-f]+) [Bb] '+OUTPUTS[name]+r'$', symbols, re.M)[1], 16)
    body_return = None

    def step(uc, addr, size, data):
        nonlocal n, exits, body_return
        if addr == entry:
            assert uc.reg_read(rv.UC_RISCV_REG_A0) == 1
            assert uc.reg_read(rv.UC_RISCV_REG_A1) == PROGRAMS[name][1]
            body_return = uc.reg_read(rv.UC_RISCV_REG_RA)
            boundaries.append(n)
        if addr == body_return:
            if corrupt:
                # Negative control only. Change an output byte just before verification.
                uc.mem_write(target, bytes([uc.mem_read(target, 1)[0] ^ 1]))
            boundaries.append(n)
            body_return = None
        if addr == 0x100c:
            checks.append(uc.reg_read(rv.UC_RISCV_REG_A0))
        if addr == 0x1004:
            exits += 1
            if exits == 2:
                uc.emu_stop()
                return
        n += 1

    cpu.hook_add(u.UC_HOOK_CODE, step)
    cpu.emu_start(0x1000, 0, count=8000000)
    assert exits == 2 and cpu.reg_read(rv.UC_RISCV_REG_PC) == 0x1004, (name, n)
    assert checks == [0 if corrupt else 0x600d0001], (name, checks)
    regs = [cpu.reg_read(getattr(rv, f'UC_RISCV_REG_X{i}')) for i in range(32)]
    assert len(boundaries) == 2
    body = boundaries[1] - boundaries[0]
    print(name, 'corruption rejected' if corrupt else 'reference PASS', n, hex(regs[10]), 'in benchmark_body', body, flush=True)
    return n, regs, body


prepare()
reference = {name: emulate(name) for name in PROGRAMS}
with (work/'reference.csv').open('w', newline='') as output:
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['program', 'instructions', 'body_instructions', 'a0', 'corrupt_symbol',
                     'corrupt_a0', 'x0_through_x31'])
    for name, (count, regs, body) in reference.items():
        _, failed, negative_body = emulate(name, corrupt=True)
        assert failed[10] == 0 and body == negative_body
        writer.writerow([name, count, body, f'{regs[10]:08x}', OUTPUTS[name],
                         f'{failed[10]:08x}', ' '.join(f'{x:08x}' for x in regs)])
if args.prepare:
    raise SystemExit(0)

COUNTERS = dict(cycles='Elapsed cycles', instructions='Num of committed RISC-V-ops',
                branch_recoveries='Num of branch prediction misses',
                decode_flushes='Num of branch prediction misses detected on decode',
                memory_recoveries='Num of memory dependency prediction misses',
                forwarding_misses='Num of store-load-forwarding misses',
                i_misses='Num of I$ misses', d_load_misses='Num of D$ load misses',
                d_store_misses='Num of D$ store misses')


def simulate(job):
    name, frozen, h = job
    key = f'{name}_{h}_{frozen}'
    d = work/key
    d.mkdir(exist_ok=True)
    code = (work/(name+'.hex')).read_bytes()
    n, registers, body = reference[name]
    row = dict(program=name, repetitions=PROGRAMS[name][1], history=h,
               memory='fixed-empty' if frozen else 'adaptive', status='FAIL',
               **dict.fromkeys(COUNTERS), main_cycles=None, main_instructions=None,
               a0=None, unicorn_instructions=n, unicorn_body=body, hex_sha256=sha(code),
               md_requests='', error='')
    evidence = [key]
    try:
        (d/'code.hex').write_bytes(code)
        (d/'reg.out.hex').unlink(missing_ok=True)
        with (d/'sim.log').open('w') as stream:
            sp.run([proc/'Project/Verilator/obj_dir/VTestMain', f'+TEST_CODE={d}',
                    f'+HBITS={h}', '+REREAD=0', f'+FIXEDMD={frozen}',
                    '+AM=-1', '+BM=-1', '+CM=-1', '+DM=-1',
                    '+MAX_TEST_CYCLES=8000000', '+MAX_NO_COMMIT_CYCLES=5000',
                    '+ENABLE_PC_GOAL=1'], cwd=proc/'Src', stdout=stream,
                   stderr=sp.STDOUT, check=True)
        log = (d/'sim.log').read_text()
        evidence += [s for s in log.splitlines() if s.startswith(
            ('PROBE ', 'MDMODE ', 'MARKER ', 'MD_EVENT ', 'Num of ', 'Elapsed cycles:',
             'Simulation result:', 'UPDATES '))]
        assert 'Simulation result: pc_goal' in log, 'PC goal missing'
        assert f'PROBE bits {h} reread 0' in log, 'history setting'
        assert f'MDMODE {frozen} PRESET -1 -1 -1 -1' in log, 'MD setting'
        for field, label in COUNTERS.items():
            row[field] = int(re.search(re.escape(label)+r':\s*(\d+)', log)[1])
        events = re.findall(r'MD_EVENT (\d+) index (\d+)', log)
        row['md_requests'] = ' '.join(f'{i}@{t}' for t, i in events)
        marks = re.findall(r'MARKER (\w+) (\d+) (\d+)', log)
        assert [int(m[0], 16) for m in marks] == [0x1008, 0x100c], 'main markers'
        row['main_cycles'] = int(marks[1][1]) - int(marks[0][1])
        row['main_instructions'] = int(marks[1][2]) - int(marks[0][2])
        regs = [int(s, 16) for s in (d/'reg.out.hex').read_text().splitlines()]
        evidence += ['GPRs and PC ' + ' '.join(f'{x:08x}' for x in regs[:33])]
        row['a0'] = f'{regs[10]:08x}'
        assert regs[:32] == registers and regs[32] == 0x1004, 'GPR or PC mismatch'
        assert row['instructions'] == n, 'retired count mismatch'
        assert regs[10] == 0x600d0001, 'kernel verification'
        row['status'] = 'PASS'
    except Exception as exc:
        row['error'] = str(exc)
    print(key, row['status'], row['cycles'], row['memory_recoveries'], row['error'], flush=True)
    return row, '\n'.join(evidence)


jobs = [(p, m, h) for p in PROGRAMS for m in (0, 1) for h in (10, 6)]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    rows, evidence = zip(*pool.map(simulate, jobs))
with (work/'runs.csv').open('w', newline='') as output:
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
(work/'evidence.txt').write_text('\n\n'.join(evidence)+'\n')
assert all(r['status'] == 'PASS' for r in rows)
for a, b in zip(rows[::2], rows[1::2]):
    assert a['hex_sha256'] == b['hex_sha256']
    print(a['program'], a['memory'], a['cycles'], b['cycles'],
          f"{100*(b['cycles']/a['cycles']-1):+.4f}%")
