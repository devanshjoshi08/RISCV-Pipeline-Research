"""Independently count branch opcodes through the retirement-probe boundary."""
from collections import Counter
import csv
import hashlib
from pathlib import Path
import sys

import unicorn
from unicorn import riscv_const as rv

from run import HERE, check, read


def reference(p):
    image = b''.join(bytes.fromhex(x)[::-1] for x in p.read_text().splitlines())
    check(len(image) == 65536, p)
    cpu = unicorn.Uc(unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32)
    cpu.mem_map(0, 65536)
    cpu.mem_map(0x80000000, 0x40000)
    cpu.mem_write(0, image)
    opcodes = Counter()

    def step(uc, pc, size, data):
        if pc == 0x1004:
            check(image[pc:pc+4] == b'\x6f\0\0\0', p)
            uc.emu_stop()
        else:
            check(size == 4 and pc < len(image), pc)
            opcodes[image[pc] & 0x7f] += 1
    cpu.hook_add(unicorn.UC_HOOK_CODE, step)
    cpu.emu_start(0x1000, 0, count=3_000_000)
    check(cpu.reg_read(rv.UC_RISCV_REG_PC) == 0x1004, p)
    regs = [cpu.reg_read(getattr(rv, f'UC_RISCV_REG_X{i}')) for i in range(32)]
    return regs, dict(program=p.stem, instructions=sum(opcodes.values())+1,
                      conditional=opcodes[0x63], jal_before_goal=opcodes[0x6f],
                      jalr_before_goal=opcodes[0x67], sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def main():
    output = csv.writer(sys.stdout,lineterminator='\n')
    refs = read(HERE.parent/('holdout' if '--holdout' in sys.argv else 'workloads')/'reference.csv')
    for i, ref in enumerate(refs):
        regs, row = reference(Path(sys.argv[1]) / (ref['program'] + '.hex'))
        check(row['instructions'] == int(ref['instructions']), ref['program'])
        check(regs == [int(x,16) for x in ref['x0_through_x31'].split()], ref['program'])
        if i == 0:
            output.writerow(row.keys())
        output.writerow(row.values())


if __name__ == '__main__':
    main()
