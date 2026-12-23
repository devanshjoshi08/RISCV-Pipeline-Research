// Darwin AArch64 loop. x0,x1 point to the same two slots. x2 delta, x3 initial,
// x4 mask, x5 offset bias, x6 iterations. No calls or non-volatile state.
.macro STEP
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endmacro

.macro EXP
.globl _$0
.p2align 6
_$0:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.p2align 5
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept $1
    STEP
.endr
    eor w11,w11,w11,lsr #15
    and x11,x11,x4
    eor x11,x11,x5
    add x11,x0,x11
    str $2,[x11]
    ldr $4,[$3]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
.endmacro

EXP probe0,1,x12,x0,x3
EXP probe1,5,x12,x0,x3
EXP probe2,1,x12,x1,x3
EXP probe3,5,x12,x1,x3
EXP probe4,1,x12,x0,w3
EXP probe5,5,x12,x0,w3
EXP probe6,1,x3,x0,x3
EXP probe7,5,x3,x0,x3
