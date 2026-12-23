// Bare-metal outer loops for XNNPACK F32 GEMM microkernels. One CPU, full panels only.
// x0=M/MR x1=N/NC x2=K*4 x3=A x4=packed W x5=C x6=minmax x7=NC
.text
.global entry
entry:
    sub sp,sp,#32
    mov x10,#(NR * 4)
    stp x10,x6,[sp]
    str x30,[sp,#16]
    mov x19,x0
    mov x20,x1
    mov x21,x2
    mov x22,x3
    mov x23,x4
    mov x24,x5
    mov x25,x7
    mul x26,x20,x25
    lsl x26,x26,#2
    mov x27,#0
    mov x28,#0
.Lnext:
    mov x0,#MR
    mov x1,x25
    mov x2,x21
    mov x4,x21
    mul x9,x27,x0
    madd x3,x9,x21,x22
    mul x10,x28,x25
    add x11,x21,#4
    madd x5,x10,x11,x23
    madd x6,x9,x26,x24
    add x6,x6,x10,lsl #2
    mov x7,x26
    bl .Lkernel
#if PANEL_FIRST
    add x27,x27,#1
    cmp x27,x19
    b.lo .Lnext
    mov x27,#0
    add x28,x28,#1
    cmp x28,x20
#else
    add x28,x28,#1
    cmp x28,x20
    b.lo .Lnext
    mov x28,#0
    add x27,x27,#1
    cmp x27,x19
#endif
    b.lo .Lnext
    ldr x30,[sp,#16]
    add sp,sp,#32
    ret
.p2align 4
.Lkernel:
#include KERNEL
