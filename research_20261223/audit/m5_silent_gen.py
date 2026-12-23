from pathlib import Path
from itertools import product
settings=list(product((1,5),(0,1),(0,1),(0,3,7)))
S=[];H=[]
for i,(d,idx,late,pad) in enumerate(settings):
 name='m5_silent_'+str(i)
 H.append(f'extern "C" Fn {name};')
 target='[x0,x14]' if idx else '[x15]'
 operand='x11' if late else 'x0'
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
    str x3,[x1]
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
    and x14,{operand},x7
    add x15,x0,x14
    ldr x3,{target}
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
""")
H.append('static Entry probes[]={')
for i,t in enumerate(settings):
 H.append('{m5_silent_'+str(i)+','+','.join(map(str,t))+'},')
H.append('};')
Path('m5_silent.S').write_text('\n'.join(S))
Path('m5_silent.inc').write_text('\n'.join(H)+'\n')
s=Path('m5_common.cc').read_text().replace('int d,idx,swap,pad,sham','int d,idx,late,pad').replace('m5_common.inc','m5_silent.inc').replace('16,32,63,64','0,16,63,64')
s=s.replace('length,index,swap,pad,sham,hits,late','length,index,late,pad,hits,redirect').replace('length,idx,swap,pad,sham','length,idx,late,pad')
s=s.replace('f(area,area,delta,initial-W,threshold,l^swap,W,0);','area[0]=initial;f(area,area+2*l,delta,initial,threshold,0,W,0);')
s=s.replace('std::fill_n(area,2,U(0));','std::fill_n(area,3,U(0));area[0]=initial;')
s=s.replace('f(area,area,delta,initial,threshold,l^swap,N,0);','f(area,area+2*l,delta,initial,threshold,0,N,0);')
s=s.replace('slots[2]{},r=initial','slots[3]{initial,0,0},r=initial').replace('++r;slots[0]=r;I state=I(r);','slots[2*l]=r;I state=I(r)^I(N-i);')
s=s.replace('&&area[1]==slots[1]','&&area[1]==slots[1]&&area[2]==slots[2]')
s=s.replace('%d,%d,%d,%d,%d,%d,%d,%d,%d,%llu','%d,%d,%d,%d,%d,%d,%d,%d,%llu')
Path('m5_silent.cc').write_text(s)
