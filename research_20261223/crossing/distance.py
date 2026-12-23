"""Shift only the first store within a fixed-size loop of independent arithmetic."""
from address import D,S,it,random,sys,subprocess,os
def kernel(j,delay,pad,gap):
    body=['add x12,x3,x2','mov w11,w3']+['eor w11,w11,w11,lsr #16','mul w11,w11,w8']*delay
    body+=['eor w11,w11,w11,lsr #15','and w11,w11,#0xffff','cmp x11,x4','cset x11,hs','add x11,x0,x11,lsl #3']
    assert 0<=gap<=len(body)
    body.insert(len(body)-gap,'str x3,[x0]')
    return f'''
.p2align 8
.globl _a{j}
_a{j}:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.p2align 5
.rept {pad}
    nop
.endr
1:
    add x3,x3,#1
    '''+'\n    '.join(body)+'''
    str x12,[x11]
    and x14,x1,x7
    add x15,x0,x14
    ldr x3,[x0]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
'''
def run(seed):
    cases=[(d,p,g)for d in (1,5)for p in range(8)for g in range(8+2*d)]
    random.Random(seed).shuffle(cases)
    p=S/('distance'+str(seed));p.mkdir(exist_ok=True)
    (p/'ops.S').write_text(''.join(kernel(j,*v)for j,v in enumerate(cases)))
    (p/'declare.hh').write_text(''.join('extern "C" Fn a%d;\n'%n for n in range(len(cases)))+'Item ops[]={\n'+''.join('{a%d,%d,%d,%d,0,0},\n'%(n,*v)for n,v in enumerate(cases))+'};\n')
    text=(D/'address.cc').read_text().replace('0,63,64','0,32,63').replace('int n=20000','int n=14000').replace('rep<9','rep<7').replace('old,load,base,place,hits,n,initial','pad,gap,base,place,hits,n,initial')
    assert text.count('0,32,63')==2
    (p/'distance.cc').write_text(text)
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-I'+str(D),p/'ops.S',p/'distance.cc','-o',p/'test'],check=True)
    with (p/'text.txt').open('w')as out:subprocess.run(['otool','-tvV',p/'test'],stdout=out,check=True)
    with (D/('distance'+str(seed)+'.csv')).open('w')as out:subprocess.run([p/'test',str(seed)],stdout=out,check=True)
if __name__=='__main__':
    for seed in sys.argv[1:]or['137','223']:run(int(seed))
