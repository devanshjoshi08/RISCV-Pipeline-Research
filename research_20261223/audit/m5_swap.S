
.globl _m5_swap_0
.p2align 8
_m5_swap_0:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_1
.p2align 8
_m5_swap_1:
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_2
.p2align 8
_m5_swap_2:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_3
.p2align 8
_m5_swap_3:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 6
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_4
.p2align 8
_m5_swap_4:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_5
.p2align 8
_m5_swap_5:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 1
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_6
.p2align 8
_m5_swap_6:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_7
.p2align 8
_m5_swap_7:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_8
.p2align 8
_m5_swap_8:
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_9
.p2align 8
_m5_swap_9:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 1 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_10
.p2align 8
_m5_swap_10:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_11
.p2align 8
_m5_swap_11:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_12
.p2align 8
_m5_swap_12:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_13
.p2align 8
_m5_swap_13:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_14
.p2align 8
_m5_swap_14:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 6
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_15
.p2align 8
_m5_swap_15:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_16
.p2align 8
_m5_swap_16:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_17
.p2align 8
_m5_swap_17:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_18
.p2align 8
_m5_swap_18:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 1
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_19
.p2align 8
_m5_swap_19:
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_20
.p2align 8
_m5_swap_20:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 1 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_21
.p2align 8
_m5_swap_21:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_22
.p2align 8
_m5_swap_22:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_23
.p2align 8
_m5_swap_23:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 1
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_24
.p2align 8
_m5_swap_24:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_25
.p2align 8
_m5_swap_25:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_26
.p2align 8
_m5_swap_26:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_27
.p2align 8
_m5_swap_27:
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_28
.p2align 8
_m5_swap_28:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_29
.p2align 8
_m5_swap_29:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 6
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_30
.p2align 8
_m5_swap_30:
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_31
.p2align 8
_m5_swap_31:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 1 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_32
.p2align 8
_m5_swap_32:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x15]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_33
.p2align 8
_m5_swap_33:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_34
.p2align 8
_m5_swap_34:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 1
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_35
.p2align 8
_m5_swap_35:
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_36
.p2align 8
_m5_swap_36:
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_37
.p2align 8
_m5_swap_37:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 3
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_38
.p2align 8
_m5_swap_38:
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_39
.p2align 8
_m5_swap_39:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 0 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_40
.p2align 8
_m5_swap_40:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 6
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
    str x12,[x11]
#if SWAP != 1 && !0
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_41
.p2align 8
_m5_swap_41:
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_42
.p2align 8
_m5_swap_42:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 4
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
    str x12,[x11]
#if SWAP != 1 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret


.globl _m5_swap_43
.p2align 8
_m5_swap_43:
    movz w8,#0x352d
    movk w8,#0x7feb,lsl #16
.rept 7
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
    str x12,[x11]
#if SWAP != 0 && !1
    and x14,x11,x7
#else
    and x14,x1,x7
#endif
    add x15,x0,x14
    ldr x3,[x0,x14]
    subs x6,x6,#1
    b.ne 1b
    mov x0,x3
    ret
