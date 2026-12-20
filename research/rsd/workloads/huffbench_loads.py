"""Map observed huffbench memory training indices to executed PCs on Unicorn."""
from collections import Counter
import csv
from pathlib import Path
import re
import subprocess
import sys

import unicorn as u
from unicorn import riscv_const as rv

work = Path(sys.argv[1])
with (work/'runs.csv').open() as data:
    rows = [row for row in csv.DictReader(data) if row['program'] == 'huffbench']
assert len(rows) == 4 and all(row['status'] == 'PASS' for row in rows)
indices = {int(event.split('@')[0]) for row in rows for event in row['md_requests'].split()}
asm = subprocess.check_output(['riscv64-elf-objdump', '-d', work/'huffbench.elf'], text=True)
cpu = u.Uc(u.UC_ARCH_RISCV, u.UC_MODE_RISCV32)
cpu.mem_map(0, 65536)
cpu.mem_map(0x80000000, 0x40000)
cpu.mem_write(0, (work/'huffbench.rom').read_bytes())
pcs = Counter()


def visit(uc, pc, size, data):
    pcs[pc] += 1
    if pc == 0x1004 and pcs[pc] == 2:
        uc.emu_stop()


cpu.hook_add(u.UC_HOOK_CODE, visit)
cpu.emu_start(0x1000, 0, count=8000000)
assert sum(pcs.values()) - 1 == int(rows[0]['instructions'])
assert cpu.reg_read(rv.UC_RISCV_REG_A0) == 0x600d0001
print('Index    Count    PC and instruction')
for index in sorted(indices):
    for pc in sorted(pcs):
        if (pc >> 2) & 1023 == index:
            line = re.search(rf'^\s*{pc:x}:.*$', asm, re.M)[0]
            print(f'{index:5} {pcs[pc]:8}    {" ".join(line.split())}')
