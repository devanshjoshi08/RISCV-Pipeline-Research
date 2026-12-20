"""Build fresh RV32 workload images and check each with its upstream verifier in Unicorn."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess as sp
import tarfile

import unicorn as u
from unicorn import riscv_const as rv

HERE = Path(__file__).resolve().parent
REV = '09c2ed8c3b7008c95d08b038de4a3f6dc103ed70'
DIGEST = '715bd9f368564cebb2694c555d35d58028fe0293ac7635a2528863fde57f0480'
PROGRAMS = {
    'depthconv': ('depthconv.c', 48, 'OUTPUT_DATA'),
    'ud': ('libud.c', 96, 'x'),
    'tarfind': ('tarfind.c', 4, 'a0'),
    'slre': ('libslre.c', 8, 'a0'),
    'nsichneu': ('libnsichneu.c', 64, 'P3_is_marked'),
    'picojpeg': ('picojpeg_test.c', 1, 'gMCUBufR'),
}
FLAGS = ['-O2', '-fwrapv', '-ffreestanding', '-fno-builtin', '-nostdlib',
         '-fno-stack-protector', '-mstrict-align', '-mabi=ilp32',
         '-march=rv32ima_zicsr_zifencei', '-DGLOBAL_SCALE_FACTOR=1', '-I.']
parser = ArgumentParser(description=__doc__)
parser.add_argument('processor', type=Path)
parser.add_argument('work', type=Path)
parser.add_argument('--pad',type=int,default=0,choices=(0,4,64,256))
args = parser.parse_args()
if not __debug__:
    raise RuntimeError('Run without Python -O')
proc, work = args.processor.resolve(), args.work.resolve()
work.mkdir(parents=True, exist_ok=True)
test = proc/'Src/Verification/TestCode'


def cmd(*words):
    sp.run(words, cwd=work, check=True)


def setup():
    archive = work/'suite.tgz'
    if not archive.exists():
        cmd('curl', '-fLsS', '--retry', '3', '-o', archive,
            f'https://codeload.github.com/embench/embench-iot/tar.gz/{REV}')
    assert sha256(archive.read_bytes()).hexdigest() == DIGEST
    sources = ['support/beebsc.c', 'support/support.h', 'support/beebsc.h',
               'src/slre/slre.h', 'src/picojpeg/libpicojpeg.c', 'src/picojpeg/picojpeg.h']
    sources += [f'src/{p}/{f}' for p, (f, _, _) in PROGRAMS.items()]
    with tarfile.open(archive) as suite:
        for path in sources:
            data = suite.extractfile(f'embench-iot-{REV}/{path}').read()
            (work/Path(path).name).write_bytes(data)
    (work/'string.h').write_text("""#include <stddef.h>
void *memset(void *, int, size_t);
void *memcpy(void *, const void *, size_t);
int memcmp(const void *, const void *, size_t);
size_t strlen(const char *);
char *strchr(const char *, int);
""")
    (work/'ctype.h').write_text("""int isdigit(int);
int isspace(int);
int isxdigit(int);
int tolower(int);
""")
    for path in ['stdio.h', 'stdlib.h', 'assert.h']:
        (work/path).write_text('/* No declarations required. */\n')
    cmd('riscv64-elf-gcc', *FLAGS, '-c', '-x', 'assembler-with-cpp',
        test/'rsd-crt.s', '-o', 'start.o')
    cmd('riscv64-elf-gcc', *FLAGS, '-c', test/'rsd-loader.c', '-o', 'loader.o')
    cmd('riscv64-elf-gcc', *FLAGS, '-c', HERE.parent/'workloads/runtime.c', 'beebsc.c')


    if args.pad:
        (work/'gap.s').write_text(f'.text\n.space {args.pad},0\n')
        cmd('riscv64-elf-gcc', *FLAGS, '-c', 'gap.s', '-o', 'gap.o')


def build(name, source, repeats):
    driver = work/(name+'_driver.c')
    driver.write_text(f"""#include "{source}"
int main(void) {{
    initialise_benchmark();
    int result = benchmark_body(1, {repeats});
    return verify_benchmark(result) == 1 ? 0x600d0001 : 0;
}}
""")
    extras = {'slre': [HERE/'ascii.c'], 'picojpeg': ['libpicojpeg.c']}.get(name, [])
    libgcc = sp.check_output(['riscv64-elf-gcc', '-mabi=ilp32', '-march=rv32im',
                              '-print-libgcc-file-name'], text=True).strip()
    cmd('riscv64-elf-gcc', *FLAGS, 'start.o', 'loader.o', *(['gap.o'] if args.pad else []), driver, *extras, 'runtime.o',
        'beebsc.o', libgcc, '-L', test, '-T', test/'rsd-ld.script', '-o', name+'.elf')
    cmd('riscv64-elf-objcopy', '-O', 'binary', '-j', '.text*', '-j', '.rodata*',
        '-j', '.srodata*', '-j', '.data*', '-j', '.sdata*', name+'.elf', name+'.bin')
    rom = bytes(4096) + (work/(name+'.bin')).read_bytes()
    assert len(rom) <= 65536
    (work/(name+'.rom')).write_bytes(rom.ljust(65536, b'\0'))
    cmd('python3', proc/'Tools/TestDriver/BinaryToHex.py', name+'.rom', name+'.hex', '65536')


def emulate(name, symbol, corrupt):
    rom = (work/(name+'.rom')).read_bytes()
    assert rom == b''.join(bytes.fromhex(line)[::-1] for line in
                           (work/(name+'.hex')).read_text().splitlines())
    cpu = u.Uc(u.UC_ARCH_RISCV, u.UC_MODE_RISCV32)
    cpu.mem_map(0, 65536)
    cpu.mem_map(0x80000000, 0x40000)
    cpu.mem_write(0, rom)
    symbols = sp.check_output(['riscv64-elf-nm', work/(name+'.elf')], text=True)
    entry = int(re.search(r'^([0-9a-f]+) [Tt] benchmark_body\b', symbols, re.M)[1], 16)
    if symbol != 'a0':
        target = int(re.search(r'^([0-9a-f]+) [BbDd] '+symbol+r'$', symbols, re.M)[1], 16)
    n = exits = conditional = 0
    sites, checks, boundaries = set(), [], []
    resume = None
    a0 = rv.UC_RISCV_REG_A0

    def step(uc, addr, size, data):
        nonlocal n, exits, resume, conditional
        if addr == entry:
            assert uc.reg_read(a0) == 1
            assert uc.reg_read(rv.UC_RISCV_REG_A1) == PROGRAMS[name][1]
            resume = uc.reg_read(rv.UC_RISCV_REG_RA)
            boundaries.append(n)
        if addr == resume:
            if corrupt:
                if symbol == 'a0':
                    uc.reg_write(a0, uc.reg_read(a0) ^ 1)
                else:
                    uc.mem_write(target, bytes([uc.mem_read(target, 1)[0] ^ 1]))
            boundaries.append(n)
            resume = None
        if resume is not None and (rom[addr] & 127) == 0x63:
            conditional += 1
            sites.add(addr)
        if addr == 0x100c:
            checks.append(uc.reg_read(a0))
        if addr == 0x1004:
            exits += 1
            if exits == 2:
                uc.emu_stop()
                return
        n += 1

    cpu.hook_add(u.UC_HOOK_CODE, step)
    cpu.emu_start(0x1000, 0, count=8000000)
    assert exits == 2 and cpu.reg_read(rv.UC_RISCV_REG_PC) == 0x1004, (name, n)
    assert checks == [0 if corrupt else 0x600d0001], (name, checks, n)
    assert len(boundaries) == 2, (name, boundaries)
    regs = [cpu.reg_read(getattr(rv, f'UC_RISCV_REG_X{i}')) for i in range(32)]
    return n, regs, boundaries[1]-boundaries[0], conditional, len(sites)


setup()
reference, manifest, failures = [], [], []
for name, (src, reps, symbol) in PROGRAMS.items():
    try:
        build(name, src, reps)
        n, regs, body, branches, sites = emulate(name, symbol, False)
        print(name, reps, 'instructions', n, 'body', body, 'branches', branches, sites, flush=True)
        _, failed, body2, branches2, sites2 = emulate(name, symbol, True)
        assert (body, branches, sites) == (body2, branches2, sites2) and failed[10] == 0
        reference.append([name, n, body, f'{regs[10]:08x}', symbol, f'{failed[10]:08x}',
                          ' '.join(f'{x:08x}' for x in regs)])
        manifest.append([name, reps, n, body, branches, sites,
                         sha256((work/(name+'.hex')).read_bytes()).hexdigest()])
        (work/(name+'.regs')).write_text(''.join(f'{x:08x}\n' for x in regs+[0x1004]))
        print(name, 'PASS including corruption rejection', flush=True)
    except Exception as exc:
        print(name, 'FAIL', repr(exc), flush=True)
        failures.append(name)
if failures:
    raise SystemExit('Failed: ' + ', '.join(failures))
for path, fields, rows in [
    ('reference.csv', 'program instructions body_instructions a0 corrupt_symbol corrupt_a0 x0_through_x31', reference),
    ('manifest.csv', 'program repetitions instructions body_instructions conditional_branches branch_sites hex_sha256', manifest),
]:
    with (work/path).open('w', newline='') as output:
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)

    if args.pad:
        # Relocation changes image digests and may leave shifted ROM pointers in registers.
        # Confirm the invariant work. The relocated reference is independently checked in E16.
        with (HERE/path).open() as inp:
            baseline = list(csv.reader(inp))[1:]
        assert [r[:-1] for r in baseline] == [[str(x) for x in row[:-1]] for row in rows]
    elif (work/path).read_bytes() != (HERE/path).read_bytes():
        raise RuntimeError(f'Frozen holdout mismatch in {path}. Check compiler and RSD versions.')
if args.pad:
    print('Relocated workload counts and verification results match the frozen holdout.')
else:
    print('All reference results, instruction counts and hex image digests match the frozen holdout.')
