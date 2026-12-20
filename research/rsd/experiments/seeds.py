"""Vary two immediates in the archived sort image. Independently validate work and output."""
import csv,struct,sys
from pathlib import Path
import unicorn as u
from unicorn import riscv_const as r
seeds=['12345678','31415926','9e3779b9','27182818']

def native(seed):
    def draw():
        nonlocal seed
        seed=(seed*1664525+1013904223)&0xffffffff
        return (seed>>8)&1023
    total=0
    for _ in range(20):
        a=sorted(draw() for _ in range(64))
        total+=a[0]+a[-1]
        for _ in range(10):
            x=draw()
            i,j=0,63
            while i<=j:
                m=(i+j)//2
                if a[m]==x:
                    total+=m
                    break
                if a[m]<x:i=m+1
                else:j=m-1
            else:total-=1
    return total
def reference(rom,answer):
    cpu=u.Uc(u.UC_ARCH_RISCV,u.UC_MODE_RISCV32)
    cpu.mem_map(0,65536)
    cpu.mem_map(0x80000000,0x40000)
    cpu.mem_write(0,rom)
    n=0
    exits=0
    checks=[]
    def step(uc,addr,size,data):
        nonlocal n,exits
        if addr==0x100c: checks.append(uc.reg_read(r.UC_RISCV_REG_A0))
        if addr==0x1004:
            exits+=1
            if exits==2:
                uc.emu_stop()
                return
        n+=1
    cpu.hook_add(u.UC_HOOK_CODE,step)
    cpu.emu_start(0x1000,0,count=8000000)
    assert exits==2 and checks==[answer]*24
    regs=[cpu.reg_read(getattr(r,'UC_RISCV_REG_X'+str(i))) for i in range(32)]
    assert regs[26]==answer*24 and regs[27]==24
    return n,regs+[0x1004]
if __name__=='__main__':
    original=Path(sys.argv[1]).read_bytes()
    dest=Path(sys.argv[2])
    dest.mkdir(exist_ok=False)
    rows=[]
    for key in seeds:
        data=bytearray(original)
        seed=int(key,16)
        assert struct.unpack_from('<I',data,0x1698)[0]==0xdeadc6b7
        assert struct.unpack_from('<I',data,0x16b4)[0]==0xeef68693
        struct.pack_into('<I',data,0x1698,((seed+2048)&0xfffff000)|0x6b7)
        struct.pack_into('<I',data,0x16b4,((seed&4095)<<20)|0x68693)
        expected=native(seed)
        n,regs=reference(bytes(data),expected)
        (dest/(key+'.hex')).write_text(''.join(data[x:x+16][::-1].hex()+'\n' for x in range(0,len(data),16)))
        (dest/(key+'.regs')).write_text(''.join(f'0x{x:08x}\n' for x in regs))
        print(key,n,expected,flush=True)
        rows.append([key,n,expected,' '.join(f'{x:08x}' for x in regs)])
    with (dest/'seeds.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(['seed','instructions','a0','registers_and_pc'])
        w.writerows(rows)
