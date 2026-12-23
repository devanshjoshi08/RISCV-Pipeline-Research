
.globl _m5_help_0
.p2align 8
_m5_help_0:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldr x16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_1
.p2align 8
_m5_help_1:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldr x16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_2
.p2align 8
_m5_help_2:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldr x16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_3
.p2align 8
_m5_help_3:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldr d2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_4
.p2align 8
_m5_help_4:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldr d2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_5
.p2align 8
_m5_help_5:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldr d2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_6
.p2align 8
_m5_help_6:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldr w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_7
.p2align 8
_m5_help_7:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldr w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_8
.p2align 8
_m5_help_8:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldr w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_9
.p2align 8
_m5_help_9:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldr s2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_10
.p2align 8
_m5_help_10:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldr s2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_11
.p2align 8
_m5_help_11:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldr s2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_12
.p2align 8
_m5_help_12:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldrb w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_13
.p2align 8
_m5_help_13:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldrb w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_14
.p2align 8
_m5_help_14:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldrb w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_15
.p2align 8
_m5_help_15:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldrh w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_16
.p2align 8
_m5_help_16:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldrh w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_17
.p2align 8
_m5_help_17:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldrh w16,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_18
.p2align 8
_m5_help_18:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldr q2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_19
.p2align 8
_m5_help_19:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldr q2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_20
.p2align 8
_m5_help_20:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldr q2,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_21
.p2align 8
_m5_help_21:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    ldr xzr,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_22
.p2align 8
_m5_help_22:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    ldr xzr,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_23
.p2align 8
_m5_help_23:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    ldr xzr,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_24
.p2align 8
_m5_help_24:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    prfm pldl1keep,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_25
.p2align 8
_m5_help_25:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    prfm pldl1keep,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_26
.p2align 8
_m5_help_26:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    prfm pldl1keep,[x5]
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_27
.p2align 8
_m5_help_27:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 0
    nop
.endr
1:
    str x3,[x1]
    add x16,x5,x7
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_28
.p2align 8
_m5_help_28:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 3
    nop
.endr
1:
    str x3,[x1]
    add x16,x5,x7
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_29
.p2align 8
_m5_help_29:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    nop
.rept 7
    nop
.endr
1:
    str x3,[x1]
    add x16,x5,x7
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
    ldr x3,[x0]
    nop
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_30
.p2align 8
_m5_help_30:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldr x16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_31
.p2align 8
_m5_help_31:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldr x16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_32
.p2align 8
_m5_help_32:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldr x16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_33
.p2align 8
_m5_help_33:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldr d2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_34
.p2align 8
_m5_help_34:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldr d2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_35
.p2align 8
_m5_help_35:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldr d2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_36
.p2align 8
_m5_help_36:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldr w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_37
.p2align 8
_m5_help_37:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldr w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_38
.p2align 8
_m5_help_38:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldr w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_39
.p2align 8
_m5_help_39:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldr s2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_40
.p2align 8
_m5_help_40:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldr s2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_41
.p2align 8
_m5_help_41:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldr s2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_42
.p2align 8
_m5_help_42:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldrb w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_43
.p2align 8
_m5_help_43:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldrb w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_44
.p2align 8
_m5_help_44:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldrb w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_45
.p2align 8
_m5_help_45:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldrh w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_46
.p2align 8
_m5_help_46:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldrh w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_47
.p2align 8
_m5_help_47:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldrh w16,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_48
.p2align 8
_m5_help_48:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldr q2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_49
.p2align 8
_m5_help_49:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldr q2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_50
.p2align 8
_m5_help_50:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldr q2,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_51
.p2align 8
_m5_help_51:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    ldr xzr,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_52
.p2align 8
_m5_help_52:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    ldr xzr,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_53
.p2align 8
_m5_help_53:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    ldr xzr,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_54
.p2align 8
_m5_help_54:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    prfm pldl1keep,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_55
.p2align 8
_m5_help_55:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    prfm pldl1keep,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_56
.p2align 8
_m5_help_56:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    prfm pldl1keep,[x5]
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_57
.p2align 8
_m5_help_57:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 0
    nop
.endr
1:
    str d0,[x1]
    add x16,x5,x7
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_58
.p2align 8
_m5_help_58:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 3
    nop
.endr
1:
    str d0,[x1]
    add x16,x5,x7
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_help_59
.p2align 8
_m5_help_59:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
    fmov d0,x3
.rept 7
    nop
.endr
1:
    str d0,[x1]
    add x16,x5,x7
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
    ldr d0,[x0]
    fmov x3,d0
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
