.macro EXP
.globl _alias_wait$0
.p2align 7
_alias_wait$0:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.p2align 5
1:
    add x3,x3,#1
    str x3,[x0,#$4]
    add x12,x3,x2
    mov w11,w3
.rept $1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,$2,x7
    add x15,x0,x14
.if $3==0
    ldr x3,[x0]
.elseif $3==1
    ldr x3,[x15]
.else
    ldr x3,[x0,x14]
.endif
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
.endmacro
EXP 0,1,x1,0,0
EXP 1,1,x1,1,0
EXP 2,1,x11,1,0
EXP 3,1,x1,2,0
EXP 4,1,x11,2,0
EXP 5,5,x1,0,0
EXP 6,5,x1,1,0
EXP 7,5,x11,1,0
EXP 8,5,x1,2,0
EXP 9,5,x11,2,0
EXP 10,1,x1,0,16
EXP 11,1,x1,1,16
EXP 12,1,x11,1,16
EXP 13,1,x1,2,16
EXP 14,1,x11,2,16
EXP 15,5,x1,0,16
EXP 16,5,x1,1,16
EXP 17,5,x11,1,16
EXP 18,5,x1,2,16
EXP 19,5,x11,2,16
