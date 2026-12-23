from pathlib import Path
import os,subprocess
D=Path(__file__).resolve().parent;S=D.parent/'scratch/crossing';S.mkdir(parents=True,exist_ok=True)
def make(layout):
    sources=['x1','x3','x9','x10','x11','x12','x13','x17']
    code=[f'''
.globl _probe{layout}
.p2align 9
_probe{layout}:
    adr x15, Lstubs{layout}
    add x5,x15,x5,lsl #4
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.p2align 6
Lmain{layout}:
    add x3,x3,#1
    add x14,x3,x2
''']
    for i in range(9,14):
        src='w3'if i==9 else 'w'+str(i-1)
        code+=['    eor w%d,%s,%s,lsr #16'%(i,src,src),'    mul w%d,w%d,w8'%(i,i)]
    code.append(f'''
    eor w17,w13,w13,lsr #15
    and w17,w17,#0xffff
    cmp x17,x4
    cset x17,hs
    add x17,x0,x17,lsl #3
    br x5
.p2align 5
''')
    if layout:code+=['    nop']*3
    code.append(f'''Laccess{layout}:
    str x3,[x1,x15]
    str x14,[x17]
    ldr x3,[x0,x16]
    subs x6,x6,#1
    b.ne Lmain{layout}
    mov x0,x3
    ret
.p2align 6
Lstubs{layout}:''')
    for k in range(64):
        r,c=divmod(63-k if layout else k,8)
        a=['    and x15,%s,x7'%sources[r],'    and x16,%s,x7'%sources[c]]
        code.extend(a[::-1]if layout else a)
        code+=[f'    b Laccess{layout}','    nop']
    return '\n'.join(code)+'\n'
if __name__=='__main__':
    asm=S/'kernel.S'
    asm.write_text(make(0)+make(1))
    subprocess.run([os.getenv('CXX','c++'),'-Wall','-Wextra','-std=c++20','-O3',asm,D/'run.cc','-o',S/'time'],check=True)
    with (S/'disassembly.txt').open('w')as out:subprocess.run(['otool','-tvV',S/'time'],check=True,stdout=out)
