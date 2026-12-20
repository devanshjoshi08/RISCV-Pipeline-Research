"""Build the eight preselected E23 images and verify positive and corrupted outputs."""
import argparse
import csv
import importlib.util
import re
import subprocess as sp
import sys
import tarfile
import traceback
from pathlib import Path

import unicorn
from unicorn import riscv_const as rv

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('e23_common', HERE.parent/'extended/prepare.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

EMBENCH = '09c2ed8c3b7008c95d08b038de4a3f6dc103ed70'
EMBENCH_DIGEST = '715bd9f368564cebb2694c555d35d58028fe0293ac7635a2528863fde57f0480'
# Use the shared builder with the newly selected BEEBS files only.
base.PROGRAMS = {
    'bubblesort': ('libbubblesort.c', 'Array'),
    'ctl-stack': ('ctl.c', 'a0'),
    'cover': ('libcover.c', 'a0'),
    'duff': ('libduff.c', 'source'),
    'expint': ('libexpint.c', 'a0'),
    'recursion': ('librecursion.c', 'a0'),
    'stringsearch1': ('stringsearch1.c', 'a0'),
}
PROGRAMS = dict(base.PROGRAMS, qrduino=('qr/one.c', '*strinbuf'))
EXTRA = {
    'ctl-stack': ['-DCTL_STACK'],
    'stringsearch1': ['fast.fwd.inc.c', 'fast.rev.d12.c', 'abort.c'],
    'qrduino': ['-DGLOBAL_SCALE_FACTOR=1', 'qr/qrframe.c', 'qr/qrencode.c',
                'qr/beebsc.c', 'move.c'],
}


def unpack(archive, prefix, paths, dest):
    with tarfile.open(archive) as suite:
        for path in paths:
            (dest/Path(path).name).write_bytes(suite.extractfile(prefix+'/'+path).read())


class NewBatch(base.Batch):
    def setup(self):
        super().setup()
        unpack(self.work/'beebs.tgz', 'beebs-'+base.REV,
               ['src/ctl/ctl.h', 'src/ctl/stack.h', 'src/stringsearch1/fast.fwd.inc.c',
                'src/stringsearch1/fast.rev.d12.c'], self.work)
        qr = self.work/'qr'
        qr.mkdir(exist_ok=True)
        archive = self.work/'suite.tgz'
        if not archive.exists():
            self.cmd('curl', '-fLsS', '--retry', '3', '-o', archive,
                     f'https://codeload.github.com/embench/embench-iot/tar.gz/{EMBENCH}')
        assert base.digest(archive) == EMBENCH_DIGEST
        unpack(archive, 'embench-iot-'+EMBENCH,
               ['support/'+n for n in ('beebsc.c', 'beebsc.h', 'support.h')] +
               ['src/qrduino/'+n for n in ('qrtest.c', 'qrframe.c', 'qrencode.c',
                                           'qrencode.h', 'qrbits.h', 'ecctable.h')], qr)
        (self.work/'assert.h').write_text('/* assert_beebs is in beebsc.h */\n')
        with (self.work/'stdlib.h').open('a') as f:
            f.write('_Noreturn void abort(void);\n')
        (self.work/'abort.c').write_text('_Noreturn void abort(void) { __builtin_trap(); }\n')
        with (self.work/'string.h').open('a') as f:
            f.write('void *memmove(void *, const void *, size_t);\n')
        (self.work/'move.c').write_text("""#include <string.h>
#include <stdint.h>
void *memmove(void *to, const void *from, size_t n) {
    unsigned char *d = to;
    const unsigned char *s = from;
    if ((uintptr_t)d <= (uintptr_t)s) {
        for (size_t i=0; i<n; ++i) d[i] = s[i];
    } else {
        while (n) { --n; d[n] = s[n]; }
    }
    return to;
}
""")
        (qr/'one.c').write_text("""#define benchmark_body qr_body
#define benchmark qr_default
#include "qrtest.c"
#undef benchmark
#undef benchmark_body
int benchmark(void) { return qr_body(1,1); }
""")

    def build(self, name, reps):
        driver = self.work/(name+'_driver.c')
        driver.write_text(self.driver(name, reps))
        self.cmd('riscv64-elf-gcc', *base.FLAGS, 'start.o', 'rsd-loader.o', driver,
                 PROGRAMS[name][0], *EXTRA.get(name, []), 'runtime.o', 'ascii.o',
                 self.libgcc, '-L', self.test, '-T', self.test/'rsd-ld.script',
                 '-o', name+'.elf')
        self.cmd('riscv64-elf-objcopy', '-O', 'binary', '-j', '.text*', '-j', '.rodata*',
                 '-j', '.srodata*', '-j', '.data*', '-j', '.sdata*', name+'.elf', name+'.bin')
        rom = bytes(4096) + (self.work/(name+'.bin')).read_bytes()
        assert len(rom) <= 65536
        (self.work/(name+'.rom')).write_bytes(rom.ljust(65536, b'\0'))
        self.cmd('python3', self.proc/'Tools/TestDriver/BinaryToHex.py',
                 name+'.rom', name+'.hex', '65536')

    def simulate(self, name, reps, symbol, corrupt=False):
        if symbol != '*strinbuf':
            return super().simulate(name, reps, symbol, corrupt)
        # The QR output is allocated from a fixed heap. Resolve the live pointer
        # at return and perturb the first data byte, preserving the pointer.
        rom = (self.work/(name+'.rom')).read_bytes()
        image = (self.work/(name+'.hex')).read_text().splitlines()
        assert rom == b''.join(bytes.fromhex(line)[::-1] for line in image)
        nm = sp.check_output(['riscv64-elf-nm', self.work/(name+'.elf')], text=True)
        addresses = {sym: int(a, 16) for a, sym in
                     re.findall(r'^([0-9a-f]+) [BbDdTt] (\S+)$', nm, re.M)}
        entry, call = addresses['benchmark_body'], addresses['benchmark']
        cpu = unicorn.Uc(unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32)
        cpu.mem_map(0, 65536)
        cpu.mem_map(0x80000000, 0x40000)
        cpu.mem_write(0, rom)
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
                addr = int.from_bytes(uc.mem_read(addresses['strinbuf'], 4), 'little')
                assert addresses['heap'] <= addr <= addresses['heap'] + 8192 - 22
                assert uc.mem_read(addr, 1)[0] == 254
                if corrupt:
                    uc.mem_write(addr, bytes([uc.mem_read(addr, 1)[0] ^ 1]))
                boundaries.append(n)
                resume = None
            if pc == call:
                calls += 1
            if resume is not None and (rom[pc] & 127) == 0x63:
                conditional += 1
                sites.add(pc)
            if pc == 0x100c:
                checks.append(uc.reg_read(a0))

        cpu.hook_add(unicorn.UC_HOOK_CODE, step)
        cpu.emu_start(0x1000, 0, count=3_000_000)
        assert cpu.reg_read(rv.UC_RISCV_REG_PC) == 0x1004, (name, n)
        assert checks == [0 if corrupt else 0x600d0001], (name, checks)
        assert len(boundaries) == 2 and calls == reps, (name, boundaries, calls, reps)
        regs = [cpu.reg_read(getattr(rv, f'UC_RISCV_REG_X{i}')) for i in range(32)]
        return n, regs, boundaries[1]-boundaries[0], conditional, len(sites)

    def run(self):
        seen = set()
        for d in ('workloads','holdout','extended'):
            with (HERE.parent/d/'reference.csv').open() as f:
                seen.update(r['program'] for r in csv.DictReader(f))
        assert len(seen) == 18 and seen.isdisjoint(PROGRAMS)
        assert not (self.work/'attempts.csv').exists(), 'Use a fresh build directory'
        self.setup()
        completed, attempted = [], []
        for name, (_, symbol) in PROGRAMS.items():
            record = dict(program=name, single_body='', repetitions='', status='FAIL', error='')
            try:
                self.build(name, 1)
                _, _, single, _, _ = self.simulate(name, 1, symbol)
                reps = max(1, (400000+single//2)//single)
                record.update(single_body=single, repetitions=reps)
                completed.append(self.checked(name, reps, symbol))
                record.update(status='PASS')
                print(name, completed[-1][1], flush=True)
            except Exception as exc:
                traceback.print_exc()
                record.update(error=repr(exc))
            attempted.append(record)
            base.write_csv(self.work/'attempts.csv', attempted)
        if completed:
            for fn, rows in zip(['reference.csv','manifest.csv','branches.csv'], zip(*completed)):
                base.write_csv(self.work/fn, rows)
        if len(completed) != len(PROGRAMS):
            raise SystemExit('See attempts.csv for failures')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('processor', type=Path)
    parser.add_argument('work', type=Path)
    args = parser.parse_args()
    NewBatch(args.processor, args.work).run()
