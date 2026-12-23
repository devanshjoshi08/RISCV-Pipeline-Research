from pathlib import Path
from itertools import product
settings=[(*r,0) for r in product((1,5),(0,1),(0,1),(0,5,13))]
settings.extend([(*r,2,1) for r in product((1,5),(0,1),(0,1))])
S=[];H=[]
for i,(d,idx,swap,pad,sham) in enumerate(settings):
 name='m5_shared_'+str(i)
 H.append(f'extern "C" Fn {name};')
 arms=['x1','x11'] if not sham else ['x1','x1']
 if swap: arms.reverse()
 target='[x0,x14]' if idx else '[x15]'
 S.append(f"""
.globl _{name}
.p2align 8
_{name}:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept {pad}
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept {d}
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,{arms[0]},x7
    b 3f
2:
    and x14,{arms[1]},x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,{target}
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
""")
H.append('static Entry probes[]={')
for i,t in enumerate(settings):
 H.append('{m5_shared_'+str(i)+','+','.join(map(str,t))+'},')
H.append('};')
Path('m5_common.S').write_text('\n'.join(S))
Path('m5_common.inc').write_text('\n'.join(H)+'\n')
