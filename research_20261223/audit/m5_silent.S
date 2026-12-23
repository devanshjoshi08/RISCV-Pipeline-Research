
.globl _m5_silent_0
.p2align 8
_m5_silent_0:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_1
.p2align 8
_m5_silent_1:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_2
.p2align 8
_m5_silent_2:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_3
.p2align 8
_m5_silent_3:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_4
.p2align 8
_m5_silent_4:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_5
.p2align 8
_m5_silent_5:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_6
.p2align 8
_m5_silent_6:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_7
.p2align 8
_m5_silent_7:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_8
.p2align 8
_m5_silent_8:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_9
.p2align 8
_m5_silent_9:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_10
.p2align 8
_m5_silent_10:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_11
.p2align 8
_m5_silent_11:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
    add x12,x3,x2
    eor w11,w3,w6
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    str x12,[x11]
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_12
.p2align 8
_m5_silent_12:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_13
.p2align 8
_m5_silent_13:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_14
.p2align 8
_m5_silent_14:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_15
.p2align 8
_m5_silent_15:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_16
.p2align 8
_m5_silent_16:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_17
.p2align 8
_m5_silent_17:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_18
.p2align 8
_m5_silent_18:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_19
.p2align 8
_m5_silent_19:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_20
.p2align 8
_m5_silent_20:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x0,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_21
.p2align 8
_m5_silent_21:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_22
.p2align 8
_m5_silent_22:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_silent_23
.p2align 8
_m5_silent_23:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
    nop
.endr
1:
    str x3,[x1]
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
    and x14,x11,x7
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
