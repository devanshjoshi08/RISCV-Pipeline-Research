
.globl _m5_shared_0
.p2align 8
_m5_shared_0:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_1
.p2align 8
_m5_shared_1:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_2
.p2align 8
_m5_shared_2:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_3
.p2align 8
_m5_shared_3:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_4
.p2align 8
_m5_shared_4:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_5
.p2align 8
_m5_shared_5:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_6
.p2align 8
_m5_shared_6:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_7
.p2align 8
_m5_shared_7:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_8
.p2align 8
_m5_shared_8:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_9
.p2align 8
_m5_shared_9:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_10
.p2align 8
_m5_shared_10:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_11
.p2align 8
_m5_shared_11:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_12
.p2align 8
_m5_shared_12:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_13
.p2align 8
_m5_shared_13:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_14
.p2align 8
_m5_shared_14:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_15
.p2align 8
_m5_shared_15:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_16
.p2align 8
_m5_shared_16:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_17
.p2align 8
_m5_shared_17:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_18
.p2align 8
_m5_shared_18:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_19
.p2align 8
_m5_shared_19:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_20
.p2align 8
_m5_shared_20:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x11,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_21
.p2align 8
_m5_shared_21:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 0
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_22
.p2align 8
_m5_shared_22:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 5
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_23
.p2align 8
_m5_shared_23:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 13
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x11,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_24
.p2align 8
_m5_shared_24:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_25
.p2align 8
_m5_shared_25:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_26
.p2align 8
_m5_shared_26:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_27
.p2align 8
_m5_shared_27:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 1
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_28
.p2align 8
_m5_shared_28:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_29
.p2align 8
_m5_shared_29:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_30
.p2align 8
_m5_shared_30:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_shared_31
.p2align 8
_m5_shared_31:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 2
    nop
.endr
1:
    add x3,x3,#1
    str x3,[x0]
    add x12,x3,x2
    mov w11,w3
.rept 5
    eor w11,w11,w11,lsr #16
    mul w11,w11,w8
.endr
    eor w11,w11,w11,lsr #15
    and w11,w11,#0xffff
    cmp x11,x4
    cset x11,hs
    add x11,x0,x11,lsl #3
    cbnz x5,2f
    and x14,x1,x7
    b 3f
2:
    and x14,x1,x7
    b 3f
3:
    str x12,[x11]
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
