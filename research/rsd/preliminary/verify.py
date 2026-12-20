"""Cross-check RV32 execution for each image and every simulated configuration."""
from pathlib import Path
import csv,sys
import unicorn as u
from unicorn import riscv_const as r
dest=Path(sys.argv[1]).resolve()
def emulate(name):
    cpu=u.Uc(u.UC_ARCH_RISCV, u.UC_MODE_RISCV32)
    cpu.mem_map(0,65536)
    cpu.mem_map(0x80000000,0x40000)
    cpu.mem_write(0,(dest/(name+'.rom')).read_bytes())
    n=0
    exits=0
    checks=[]
    def step(uc,addr,size,data):
        nonlocal n,exits
        if addr==0x100c:
            checks.append(uc.reg_read(r.UC_RISCV_REG_A0))
        if addr==0x1004:
            exits+=1
            if exits==2:
                uc.emu_stop()
                return
        n+=1
    cpu.hook_add(u.UC_HOOK_CODE,step)
    cpu.emu_start(0x1000,0,count=8000000)
    assert exits==2 and cpu.reg_read(r.UC_RISCV_REG_PC)==0x1004
    regs=[cpu.reg_read(getattr(r,'UC_RISCV_REG_X'+str(i))) for i in range(32)]
    return n,regs,checks
ref={}
with (dest/'runs.csv').open() as f:
    for row in csv.DictReader(f):
        name=row['program']+'_'+row['calls']
        if name not in ref: ref[name]=emulate(name)
        n,expected,checks=ref[name]
        key=name+'_'+row['history']+'_'+row['reread']
        regs=[int(s,16) for s in (dest/key/'reg.out.hex').read_text().splitlines()]
        assert regs[:32]==expected and regs[32]==0x1004 and int(row['instructions'])==n, key
        assert len(checks)==int(row['calls']) and set(checks)=={regs[10]}
        print('PASS',key,n,'committed instructions, 32 final GPRs, exit PC, a0',hex(regs[10]),flush=True)
