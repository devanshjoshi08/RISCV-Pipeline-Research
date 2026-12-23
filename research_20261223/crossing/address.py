from pathlib import Path
import itertools as it,random,sys,subprocess,os
from build import D,S
def asm(n,delay,old,load,base,place):
    regs=[f'[x{base}]',f'[x{base},xzr]',f'[x{base},x7]',f'[x{base},#0]']
    modes=['[x0]','[x0,xzr]','[x0,x7]','[x0,#0]']
    first=('stur'if old==3 else 'str')+' x3,'+regs[old]
    last=('ldur'if load==3 else 'ldr')+' x3,'+modes[load]
    return f'''
.p2align 8
.globl _a{n}
_a{n}:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.p2align 5
1:
    add x3,x3,#1
    {first if not place else ''}
    add x12,x3,x2
    mov w11,w3
.rept {delay}
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    {first if place else ''}
    str x12,[x11]
    and x14,x1,x7
    add x15,x0,x14
    {last}
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
'''
def build(seed):
    cases=list(it.product([1,5],range(4),range(4),[0,1],range(2)))
    random.Random(seed).shuffle(cases)
    p=S/('encoding'+str(seed));p.mkdir(exist_ok=True)
    (p/'ops.S').write_text(''.join(asm(n,*v)for n,v in enumerate(cases)))
    (p/'declare.hh').write_text(''.join('extern "C" Fn a%d;\n'%n for n in range(len(cases)))+'Item ops[]={\n'+''.join('{a%d,%d,%d,%d,%d,%d},\n'%(n,*v)for n,v in enumerate(cases))+'};\n')
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra','-I'+str(p),p/'ops.S',D/'address.cc','-o',p/'test'],check=True)
    with (p/'asm.txt').open('w')as out:subprocess.run(['otool','-tvV',p/'test'],stdout=out,check=True)
    with (D/('address'+str(seed)+'.csv')).open('w')as out:subprocess.run([p/'test',str(seed)],stdout=out,check=True)
if __name__=='__main__':
    for seed in sys.argv[1:]or['17','71']:build(int(seed))
