"""Post-selection check of the one excluded program. Leave its original verifier intact."""
import hashlib
from pathlib import Path
import re
import struct
import sys

import unicorn
from unicorn import riscv_const

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'unseen'))
import audit

if not __debug__:
    raise RuntimeError('Enable assertions')
d=Path(sys.argv[1])
audit.check_elf(d, 'mergesort')
src=(d/'beebs/src/mergesort/libmergesort.c').read_text()
values,indices=[list(map(int,x.split(','))) for x in
                re.findall(r'^\s+int exp_\w+\[\] = \{(.*?)\};',src,re.M)]
supplied=list(zip(values,indices,strict=True))
assert len(supplied)==100
# The random, mostly descending, mostly ascending and jittered cases each
# consume 100 samples before the ninth (mostly equal) case.
seed=0
items=[]
for i in range(500):
    seed=(seed*1103515245+12345)&0x7fffffff
    if i>=400:
        items.append((1000+((seed>>16)*4)//32767,i-400))
rebuilt=sorted(items,key=lambda a:a[0])
cpu=unicorn.Uc(unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32)
cpu.mem_map(0,65536)
cpu.mem_map(0x80000000,0x40000)
cpu.mem_write(0,(d/'mergesort.rom').read_bytes())
cpu.emu_start(0x1000,0x1004,count=3000000)
assert cpu.reg_read(riscv_const.UC_RISCV_REG_PC)==0x1004
assert cpu.reg_read(riscv_const.UC_RISCV_REG_A0)==0
address=int(audit.symbols(d/'mergesort.elf')['array1'],16)
observed=list(struct.iter_unpack('<ii',cpu.mem_read(address,800)))
assert observed==rebuilt and observed!=supplied
print('reference,records,different_values,different_indexes,different_pairs,pairs_sha256')
for source,data in [('upstream',supplied),('regenerated',rebuilt),('rv32',observed)]:
    packed=b''.join(struct.pack('<ii',v,i) for v,i in data)
    pairs=list(zip(data,observed,strict=True))
    print(source,len(data),sum(a[0]!=b[0] for a,b in pairs),sum(a[1]!=b[1] for a,b in pairs),
          sum(a!=b for a,b in pairs),hashlib.sha256(packed).hexdigest(),sep=',')
