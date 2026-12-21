"""Generate fixed-PC branch microbenchmarks for RSD. No dynamic binary inputs."""
from pathlib import Path
import csv,sys,subprocess as sp,hashlib,re
here=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve();out.mkdir()
assert __debug__
sp.run(['cc','-O2','-std=c11',here/'../unseen/rv32.c','-o',out/'ref'],check=True)
cases=[(p,119) for p in (1,2,3,4,5,6,12)]+[(1,93),(1,156),(1,157),(2,239),(4,19)]
def case(p,n):
    assert (n+1)%p==0
    name=f'p{p:02d}n{n:03d}'
    # T,N,...,N in each period. Flip the final bit of the final period.
    seq=bytes(int((j%p==0)^(j==n)) for j in range(n+1))*48
    total=len(seq)
    checksum=seq.count(0)
    src=f'''.option norvc
.option norelax
.text
.global _start
_start:
 jal ra, init
end: j end
init:
 li s0, 0
 lui s1,{(total+2048)>>12}
 addi s1,s1,{((total+2048)&4095)-2048}
 li s2, 0
 li s3, 0
 la s4, again
 j again
finish:
 j verify
again:
 sltiu t0,s2,1
 xori t1,s3,{n}
 sltiu t1,t1,1
 xor t0,t0,t1
point:
 bnez t0,taken
 addi s0,s0,1
taken:
 addi s2,s2,1
 sltiu t2,s2,{p}
 neg t2,t2
 and s2,s2,t2
 addi s3,s3,1
 addi t1,t1,-1
 and s3,s3,t1
 addi s1,s1,-1
 sltiu t3,s1,1
 slli t3,t3,2
 sub t3,s4,t3
 jr t3
verify:
 li a0,{checksum}
 xor a0,a0,s0
 sltiu a0,a0,1
 neg a0,a0
 li t0,0x600d0001
 and a0,a0,t0
 ret
'''
    def build(corrupt):
        f=out/(name+('_bad' if corrupt else ''))
        code=src
        # One-off accumulator perturbation prior to all events.
        if corrupt:code=src.replace('li s0, 0','li s0, 1')
        f.with_suffix('.S').write_text(code)
        sp.run(['riscv64-elf-gcc','-march=rv32im','-mabi=ilp32','-nostdlib','-nostartfiles',
                '-Wl,-Ttext=0x1000,--no-relax',f.with_suffix('.S'),'-o',f.with_suffix('.elf')],check=True)
        sp.run(['riscv64-elf-objcopy','-j','.text','-O','binary',f.with_suffix('.elf'),f.with_suffix('.bin')],check=True)
        sym={k:int(a,16) for a,k in re.findall(r'^(\w+) \w (\w+)$',sp.check_output(['riscv64-elf-nm',f.with_suffix('.elf')],text=True),re.M)}
        assert sym['finish']+4==sym['again']
        data=(bytes(4096)+f.with_suffix('.bin').read_bytes()).ljust(65536,b'\0')
        f.with_suffix('.rom').write_bytes(data)
        path=f.with_suffix('.hex')
        path.write_text(''.join(data[i:i+16][::-1].hex()+'\n' for i in range(0,65536,16)))
        result=sp.check_output([out/'ref',f.with_suffix('.rom'),f.with_suffix('.trace'),'1008','0','0','80000000','500000'],text=True)
        regs,counts=result.strip().splitlines();v=list(map(int,counts.split()))
        assert f.with_suffix('.trace').read_text()==''.join(f"{sym['point']} {i}\n" for i in seq)
        assert v[3]==total and int(regs.split()[10],16)==(0 if corrupt else 0x600d0001)
        instructions=sum(v[:8:2])
        assert int(regs.split()[8],16)==checksum+int(corrupt)
        return [name,instructions,'600d0001','00000000',regs.strip()],[name,instructions,total,v[8],v[9],hashlib.sha256(path.read_bytes()).hexdigest()],sym['point']
    orig=build(False)
    bad=build(True)
    assert orig[2]==bad[2] and orig[1][1:5]==bad[1][1:5]
    return orig
rows=[case(p,n) for p,n in cases]
assert len({r[2] for r in rows})==1
for i,(file,cols) in enumerate([('reference','program instructions a0 corrupt_a0 x0_through_x31'),('branches','program instructions conditional jal_before_goal jalr_before_goal sha256')]):
    with (out/(file+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(cols.split());w.writerows(r[i] for r in rows)
print('verified',len(rows),'images and perturbations, PC',hex(rows[0][2]))
