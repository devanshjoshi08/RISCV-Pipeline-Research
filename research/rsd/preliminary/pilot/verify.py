"""Independent RV32 instruction and register check for a completed pilot run."""
from pathlib import Path
import csv,sys
import unicorn as u
from unicorn import riscv_const as r
root = Path(sys.argv[1]).resolve()
def emulate(p):
    cpu = u.Uc(u.UC_ARCH_RISCV, u.UC_MODE_RISCV32)
    cpu.mem_map(0,65536)
    cpu.mem_map(0x80000000,0x40000)
    cpu.mem_write(0,(root/(p+'.rom')).read_bytes())
    n=0
    ended=[False]
    def step(uc, addr, size, data):
        nonlocal n
        n+=1
        # Count the first j _end at 0x1004. Stop on its second visit.
        if addr==0x1004:
            if ended[0]:
                n-=1
                uc.emu_stop()
            ended[0]=True
    cpu.hook_add(u.UC_HOOK_CODE,step)
    cpu.emu_start(0x1000, 0, count=1500000)
    assert cpu.reg_read(r.UC_RISCV_REG_PC)==0x1004
    regs=[cpu.reg_read(getattr(r,'UC_RISCV_REG_X'+str(i))) for i in range(32)]
    return n,regs
seen={}
with (root/'results.csv').open() as f:
    for row in csv.DictReader(f):
        p,k=row['program'],row['variant']
        if p not in seen:
            seen[p]=emulate(p)
        n,ref=seen[p]
        regs=[int(x,16) for x in (root/(p+'_'+k)/'reg.out.hex').read_text().splitlines()]
        diff=[(i,hex(a),hex(b)) for i,(a,b) in enumerate(zip(ref,regs)) if a!=b]
        print(p,k,'Unicorn incl. exit jump',n,'RSD',row['instructions'],'register differences',diff)
        if n!=int(row['instructions']) or diff or len(regs)<33 or regs[32]!=0x1004:
            raise SystemExit(f'FAILED {p} {k}')
print('PASS. Each run matched the instruction count including the exit jump and all 32 final integer registers.')
