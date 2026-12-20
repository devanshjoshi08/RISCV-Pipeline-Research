"""Build frozen BEEBS RV32 images, inject output faults and produce E16 references."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess as sp
import sys
import tarfile
import traceback

import unicorn
from unicorn import riscv_const as rv

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent/'e12'))
from count_reference import reference

REV = '049ded9f3aeb5591f553879d3a0376b8614e9422'
ARCHIVE = '0f608bdf00c30b6aaf7c5b81d887fa244281b581f0a69d326c9a5a5288286f31'
PROGRAMS = {
    'dijkstra': ('dijkstra_small.c', 'output'),
    'levenshtein': ('liblevenshtein.c', 'a0'),
    'fdct': ('libfdct.c', 'block'),
    'aha-compress': ('compress_test.c', 'a0'),
    'strstr': ('libstrstr.c', 'a0'),
    'tarai': ('libtarai.c', 'a0'),
    'cnt': ('cnt.c', 'a0'),
}
FLAGS = ['-std=gnu11', '-O2', '-fwrapv', '-ffreestanding', '-fno-builtin',
         '-fno-lto', '-nostdlib', '-fno-stack-protector', '-mstrict-align',
         '-mabi=ilp32', '-march=rv32im_zicsr_zifencei', '-I.']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


class Batch:
    call = "benchmark"

    def __init__(self, proc, work, pad=0):
        self.proc, self.work, self.pad = proc.resolve(), work.resolve(), pad
        self.test = self.proc/'Src/Verification/TestCode'
        self.work.mkdir(parents=True, exist_ok=True)
        self.libgcc = sp.check_output(['riscv64-elf-gcc', '-mabi=ilp32', '-march=rv32im',
                                       '-print-libgcc-file-name'], text=True).strip()

    def cmd(self, *words):
        sp.run(words, cwd=self.work, check=True)

    def setup(self):
        archive = self.work/'beebs.tgz'
        if not archive.exists():
            self.cmd('curl', '-fLsS', '--retry', '3', '-o', archive,
                     f'https://codeload.github.com/mageec/beebs/tar.gz/{REV}')
        assert digest(archive) == ARCHIVE, 'unexpected BEEBS tarball'
        paths = ['support/support.h'] + [f'src/{p}/{f}' for p, (f, _) in PROGRAMS.items()]
        with tarfile.open(archive) as suite:
            for path in paths:
                data = suite.extractfile(f'beebs-{REV}/{path}').read()
                (self.work/Path(path).name).write_bytes(data)
        (self.work/'string.h').write_text("""#include <stddef.h>
void *memset(void *, int, size_t);
void *memcpy(void *, const void *, size_t);
int memcmp(const void *, const void *, size_t);
size_t strlen(const char *);
char *strchr(const char *, int);
""")
        (self.work/'ctype.h').write_text("""int isdigit(int);
int isspace(int);
int isxdigit(int);
int tolower(int);
""")
        for name in ['stdio.h', 'stdlib.h']:
            (self.work/name).write_text('#include <stddef.h>\n')
        self.cmd('riscv64-elf-gcc', *FLAGS, '-c', '-x', 'assembler-with-cpp',
                 self.test/'rsd-crt.s', '-o', 'start.o')
        self.cmd('riscv64-elf-gcc', *FLAGS, '-c', self.test/'rsd-loader.c',
                 HERE.parent/'workloads/runtime.c', HERE.parent/'holdout/ascii.c')
        if self.pad:
            (self.work/'gap.s').write_text(f'.text\n.space {self.pad},0\n')
            self.cmd('riscv64-elf-gcc', '-mabi=ilp32', '-march=rv32im', '-c', 'gap.s')

    def driver(self, name, reps):
        return f"""#include "support.h"
void initialise_benchmark(void);
volatile unsigned repetitions = {reps};
__attribute__((noinline)) int benchmark_body(unsigned n) {{
    int result = 0;
    while (n--) {{
        initialise_benchmark();
        result = benchmark();
    }}
    return result;
}}
int main(void) {{
    int result = benchmark_body(repetitions);
    return verify_benchmark(result) == 1 ? 0x600d0001 : 0;
}}
"""

    def build(self, name, reps):
        source, _ = PROGRAMS[name]
        driver = self.work/(name+'_driver.c')
        driver.write_text(self.driver(name, reps))
        self.cmd('riscv64-elf-gcc', *FLAGS, 'start.o', 'rsd-loader.o',
                 *(['gap.o'] if self.pad else []), driver, source, 'runtime.o', 'ascii.o',
                 self.libgcc, '-L', self.test, '-T', self.test/'rsd-ld.script', '-o', name+'.elf')
        self.cmd('riscv64-elf-objcopy', '-O', 'binary', '-j', '.text*', '-j', '.rodata*',
                 '-j', '.srodata*', '-j', '.data*', '-j', '.sdata*', name+'.elf', name+'.bin')
        rom = bytes(4096) + (self.work/(name+'.bin')).read_bytes()
        assert len(rom) <= 65536
        (self.work/(name+'.rom')).write_bytes(rom.ljust(65536, b'\0'))
        self.cmd('python3', self.proc/'Tools/TestDriver/BinaryToHex.py',
                 name+'.rom', name+'.hex', '65536')

    def simulate(self, name, reps, symbol, corrupt=False):
        rom = (self.work/(name+'.rom')).read_bytes()
        assert rom == b''.join(bytes.fromhex(line)[::-1] for line in
                               (self.work/(name+'.hex')).read_text().splitlines())
        cpu = unicorn.Uc(unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32)
        cpu.mem_map(0, 65536)
        cpu.mem_map(0x80000000, 0x40000)
        cpu.mem_write(0, rom)
        nm = sp.check_output(['riscv64-elf-nm', self.work/(name+'.elf')], text=True)
        def address(sym):
            return int(re.search(r'^([0-9a-f]+) [BbDdTt] '+sym+r'$', nm, re.M)[1], 16)
        entry, kernel = address('benchmark_body'), address(self.call)
        if symbol != 'a0':
            target = address(symbol)
        n = calls = conditional = 0
        sites, checks, boundaries = set(), [], []
        resume = None
        a0 = rv.UC_RISCV_REG_A0

        def step(uc, pc, size, _):
            nonlocal n, calls, resume, conditional
            n += 1
            if pc == 0x1004:
                uc.emu_stop()
                return
            if pc == entry:
                assert uc.reg_read(a0) == reps
                resume = uc.reg_read(rv.UC_RISCV_REG_RA)
                boundaries.append(n)
            if pc == resume:
                if corrupt:
                    if symbol == 'a0':
                        uc.reg_write(a0, uc.reg_read(a0) ^ 1)
                    else:
                        uc.mem_write(target, bytes([uc.mem_read(target, 1)[0] ^ 1]))
                boundaries.append(n)
                resume = None
            if pc == kernel:
                calls += 1
            if resume is not None and (rom[pc] & 127) == 0x63:
                conditional += 1
                sites.add(pc)
            if pc == 0x100c:
                checks.append(uc.reg_read(a0))

        cpu.hook_add(unicorn.UC_HOOK_CODE, step)
        cpu.emu_start(0x1000, 0, count=3_000_000)
        assert cpu.reg_read(rv.UC_RISCV_REG_PC) == 0x1004, (name, n)
        assert checks == [0 if corrupt else 0x600d0001], (name, checks, n)
        assert len(boundaries) == 2 and calls == reps, (name, boundaries, calls, reps)
        regs = [cpu.reg_read(getattr(rv, f'UC_RISCV_REG_X{i}')) for i in range(32)]
        return n, regs, boundaries[1]-boundaries[0], conditional, len(sites)

    def checked(self, name, reps, symbol):
        self.build(name, reps)
        n, regs, body, branches, sites = self.simulate(name, reps, symbol)
        _, failed, body2, branches2, sites2 = self.simulate(name, reps, symbol, True)
        assert (body, branches, sites) == (body2, branches2, sites2) and failed[10] == 0
        image = self.work/(name+'.hex')
        gprs, row = reference(image)
        assert gprs == regs and regs[10] == 0x600d0001
        assert n == row['instructions'] and row['sha256'] == digest(image)
        (self.work/(name+'.regs')).write_text(''.join(f'{x:08x}\n' for x in regs+[0x1004]))
        ref = dict(program=name, instructions=n, body_instructions=body, a0=f'{regs[10]:08x}',
                   corrupt_symbol=symbol, corrupt_a0=f'{failed[10]:08x}',
                   x0_through_x31=' '.join(f'{x:08x}' for x in regs))
        manifest = dict(program=name, repetitions=reps, instructions=n, body_instructions=body,
                        conditional_branches=branches, branch_sites=sites, hex_sha256=digest(image))
        return ref, manifest, row

    def run(self, scale):
        self.setup()
        completed, attempted = [], []
        for name, (_, symbol) in PROGRAMS.items():
            record = dict(program=name, single_body='', repetitions='', status='FAIL', error='')
            try:
                self.build(name, 1)
                _, _, single, _, _ = self.simulate(name, 1, symbol)
                reps = max(1, (350000+single//2)//single) * scale
                record.update(single_body=single, repetitions=reps)
                completed.append(self.checked(name, reps, symbol))
                record.update(status='PASS')
                print(name, completed[-1][1], flush=True)
            except Exception as exc:
                traceback.print_exc()
                record.update(error=repr(exc))
            attempted.append(record)
            write_csv(self.work/'attempts.csv', attempted)
        if completed:
            for path, records in zip(['reference.csv','manifest.csv','branches.csv'], zip(*completed)):
                write_csv(self.work/path, records)
        if len(completed) != len(PROGRAMS):
            raise SystemExit('See attempts.csv for failures')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without Python -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('processor', type=Path)
    parser.add_argument('work', type=Path)
    parser.add_argument('--pad', type=int, default=0, choices=(0,4,64,256))
    parser.add_argument('--scale', type=int, default=1, choices=(1,4))
    args = parser.parse_args()
    Batch(args.processor, args.work, args.pad).run(args.scale)
