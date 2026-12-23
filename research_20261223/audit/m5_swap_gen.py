from pathlib import Path
from itertools import product
import random
rng=random.Random(717)
settings=[]
for d,idx in product((1,5),(0,1)):
 padlist=list(range(8));rng.shuffle(padlist)
 for i,pad in enumerate(padlist):settings.append((d,idx,i&1,pad,0))
 for i,pad in enumerate((0,4,7)):settings.append((d,idx,i&1,pad,1))
S=[];H=[]
for i,(d,idx,swap,pad,sham) in enumerate(settings):
 name='m5_swap_'+str(i)
 H.append(f'extern "C" Fn {name};')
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
    str x12,[x11]
#if SWAP != {swap} && !{sham}
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,{target}
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
""")
H.append('static Entry probes[]={')
for i,t in enumerate(settings):
 H.append('{m5_swap_'+str(i)+','+','.join(map(str,t))+'},')
H.append('};')
Path('m5_swap.S').write_text('\n'.join(S))
Path('m5_swap.inc').write_text('\n'.join(H)+'\n')
driver=Path('m5_common.cc').read_text().replace('m5_common.inc','m5_swap.inc')
driver=driver.replace('for(int h:{16,32,63,64})for(int l:{0,1})panel.push_back({j,h,l});','for(int h:{16,63,64})panel.push_back({j,h,0});')
driver=driver.replace('l^swap','0').replace('sham,h,l,initial','sham,h,swap^SWAP,initial')
Path('m5_swap.cc').write_text(driver)
