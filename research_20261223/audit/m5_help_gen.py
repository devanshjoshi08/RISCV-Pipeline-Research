from pathlib import Path
from itertools import product
settings=list(product((0,1),range(10),(0,3,7)))
ops=['ldr x16,[x5]','ldr d2,[x5]','ldr w16,[x5]','ldr s2,[x5]','ldrb w16,[x5]','ldrh w16,[x5]','ldr q2,[x5]','ldr xzr,[x5]','prfm pldl1keep,[x5]','add x16,x5,x7']
S=[];H=[]
for i,(fp,op,off) in enumerate(settings):
 name='m5_help_'+str(i)
 H.append(f'extern "C" Fn {name};')
 old='d0' if fp else 'x3'
 warm='fmov d0,x3' if fp else 'nop'
 back='fmov x3,d0' if fp else 'nop'
 S.append(f"""
.globl _{name}
.p2align 8
_{name}:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    {warm}
.rept {off}
    nop
.endr
1:
    str {old},[x1]
    {ops[op]}
.rept 8
    add x17,x0,x7
.endr
    add x12,x3,x2
    eor w11,w3,w6
.rept 5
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
 H.append('{m5_help_'+str(i)+','+','.join(map(str,t))+'},')
H.append('};')
Path('m5_help.S').write_text('\n'.join(S))
Path('m5_help.inc').write_text('\n'.join(H)+'\n')
s=Path('m5_dist.cc').read_text().replace('U*,U,U);','void*,U,U);')
s=s.replace('int d,fp,mix,pad,extra;','int fp,op,pad;').replace('m5_dist.inc','m5_help.inc')
s=s.replace('for(int a:{0,1})if(!a||probes[j].extra)','for(int a:{0,1,4,8,24,64,4096})')
s=s.replace('length,fp,mix,pad,extra','fp,op,pad')
s=s.replace('U area[128]','U area[1024]').replace('area+3*a','(unsigned char*)area+a')
s=s.replace('for(int k=0;k<length;k++)','for(int k=0;k<5;k++)')
s=s.replace('if(mix)for(int k=0;k<pad/4;k++)assert(area[k+4]==old);','')
s=s.replace('%d,%d,%d,%d,%d,%d,%d,%d,%d,%llu','%d,%d,%d,%d,%d,%d,%d,%llu')
Path('m5_help.cc').write_text(s)
