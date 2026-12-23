from pathlib import Path
from itertools import product
settings=list(product((1,5),(0,1),(0,1),(0,8,16,32,64,96,128,192,256),(0,1)))
S=[];H=[]
for i,(d,fp,mix,pad,extra) in enumerate(settings):
 name='m5_dist_'+str(i)
 H.append(f'extern "C" Fn {name};')
 old='d0' if fp else 'x3'
 scratch='d2' if fp else 'x16'
 warm='fmov d0,x3' if fp else 'nop'
 back='fmov x3,d0' if fp else 'nop'
 obs=f'ldr {scratch},[x5]' if extra else 'add x16,x0,x7'
 filler='\n'.join(f'    str x3,[x0,#{32+8*(k//4)}]' if mix and k%4==3 else '    add x17,x0,x7' for k in range(pad))
 S.append(f"""
.globl _{name}
.p2align 8
_{name}:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    {warm}
.p2align 5
1:
    str {old},[x1]
    {obs}
{filler}
    add x12,x3,x2
    eor w11,w3,w6
.rept {d}
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    ldr {old},[x0]
    {back}
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
""")
H.append('static Entry probes[]={')
for i,t in enumerate(settings):
 H.append('{m5_dist_'+str(i)+','+','.join(map(str,t))+'},')
H.append('};')
Path('m5_dist.S').write_text('\n'.join(S))
Path('m5_dist.inc').write_text('\n'.join(H)+'\n')
