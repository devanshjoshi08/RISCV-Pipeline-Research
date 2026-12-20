"""Run identical RV32 test programs on two builds of the RSD processor."""
from pathlib import Path
import subprocess as sp
import sys, re, hashlib, csv, shutil, concurrent.futures
ART = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve()
DEST = Path(sys.argv[2]).resolve()
DEST.mkdir(parents=True,exist_ok=True)
TEST = SRC/'rsd/Processor/Src/Verification/TestCode'
PROGRAMS = ['branch_heavy','sort','compute_heavy']
CORES = {'stock10':'rsd','mask6':'six'}
gcc='riscv64-elf-gcc'
flags = ['-O2','-fwrapv','-ffreestanding','-fno-builtin','-nostdlib','-fno-stack-protector','-mstrict-align','-mabi=ilp32','-march=rv32ima_zicsr_zifencei']
def cmd(*args,cwd=DEST):
    sp.run(args, check=True, cwd=cwd)
cmd(gcc,*flags,'-c','-x','assembler-with-cpp', TEST/'rsd-crt.s','-o','start.o')
cmd(gcc,*flags,'-c',TEST/'rsd-loader.c','-o','loader.o')
def prepare(name):
    s=(ART/'inputs'/f'bench_{name}.c').read_text()
    s=re.sub(r'^(?:#define RESULT_|static unsigned int csr_|    unsigned int [cibm][01] = csr_|    // Snapshot|    // Store deltas).*\n','',s, flags=re.M)
    s=s.split('    RESULT_CYCLES')[0].rstrip()+'\n    return checksum;\n}\n'
    s=re.sub(r'//[^\n]*Results stored to dmem[^\n]*\n','',s)
    assert 'csr_' not in s and 'int main' in s and 'volatile int checksum' in s
    (DEST/(name+'.c')).write_text(s)
    (DEST/(name+'_host.c')).write_text('#include <stdio.h>\n#define main kernel\n#include "'+name+'.c"\n#undef main\nint main(void) { printf("%08x\\n",(unsigned)kernel()); }\n')
    cmd('cc','-O2','-fwrapv',name+'_host.c','-o',name+'_host')
    expected=int(sp.check_output([DEST/(name+'_host')],text=True),16)
    cmd(gcc,*flags,'start.o','loader.o',name+'.c','-L',TEST,'-T',TEST/'rsd-ld.script','-o',name+'.elf')
    cmd('riscv64-elf-objcopy','-O','binary','-j','.text*','-j','.rodata*','-j','.srodata*','-j','.data*','-j','.sdata*',name+'.elf',name+'.bin')
    rom=bytes(4096)+(DEST/(name+'.bin')).read_bytes()
    assert len(rom)<=65536
    (DEST/(name+'.rom')).write_bytes(rom.ljust(65536,b'\0'))
    cmd(sys.executable,SRC/'rsd/Processor/Tools/TestDriver/BinaryToHex.py',name+'.rom',name+'.hex','65536')
    print(name, f'expected a0 {expected:08x}',flush=True)
    return expected
expected={p:prepare(p) for p in PROGRAMS}
def simulate(pair):
    p,k=pair
    root=SRC/CORES[k]/'Processor'
    d=DEST/(p+'_'+k)
    d.mkdir(exist_ok=True)
    shutil.copyfile(DEST/(p+'.hex'),d/'code.hex')
    with open(d/'sim.log','w') as f:
        sp.run([root/'Project/Verilator/obj_dir/VTestMain','+TEST_CODE='+str(d),'+MAX_TEST_CYCLES=2500000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=root/'Src',stdout=f,stderr=sp.STDOUT,check=True)
    log=(d/'sim.log').read_text()
    def count(label):
        return int(re.search(re.escape(label)+r':\s*(\d+)',log).group(1))
    regs=(d/'reg.out.hex').read_text().splitlines()
    a0=int(regs[10],16)
    assert 'Simulation result: pc_goal' in log and a0==expected[p],(p,k,a0,expected[p])
    retired=count('Num of committed RISC-V-ops')
    cycles=count('Elapsed cycles')
    row=dict(program=p,variant=k,cycles=cycles,instructions=retired,IPC=round(retired/cycles,6),
        branch_miss=count('Num of branch prediction misses'),decode_miss=count('Num of branch prediction misses detected on decode'),
        a0=f'{a0:08x}',host_expected=f'{expected[p]:08x}',sha256=hashlib.sha256((d/'code.hex').read_bytes()).hexdigest())
    print(p,k,cycles,retired,row['branch_miss'],flush=True)
    return row
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    rows=list(pool.map(simulate,[(p,k) for p in PROGRAMS for k in CORES]))
for a,b in zip(rows[::2],rows[1::2]):
    assert a['sha256']==b['sha256'] and a['instructions']==b['instructions'], (a,b)
    print(a['program'], 'cycle reduction %.3f%%' % (100*(1-b['cycles']/a['cycles'])))
with open(DEST/'results.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
