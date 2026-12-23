// x0 trip count, x1 points at 0 or 255 byte thresholds.
// Select n or n + 1. Hash both the intermediate data and every result.
// 12 multiply-adds are always present. Independent mode bypasses them at CMP.
.text
.macro choice name consumer free
.p2align 7
.global _\name
_\name:
    mov w4,#23
    mov w5,#3
    mov w6,#17
    mov w7,#11
    mov w9,#0
    mov w10,#0
0:
    ldrb w11,[x1],#1
    mov w12,w0
    add w13,w0,#1
    .rept 12
        madd w7,w7,w5,w6
    .endr
    and w7,w7,#127
    add w10,w10,w7
    .if \free
        cmp w4,w11
    .else
        cmp w7,w11
    .endif
    .if \consumer == 0
        csel w7,w12,w13,lo
    .elseif \consumer == 1
        csinc w7,w12,w12,lo
    .elseif \consumer == 2
        adc w7,w12,wzr
    .elseif \consumer == 3
        mov w7,w12
        b.lo 1f
        add w7,w7,#1
1:
    .elseif \consumer == 4
        csel w7,w13,w12,hs
    .else
        cset w7,hs
        add w7,w7,w12
    .endif
    add w9,w9,w7
    subs w0,w0,#1
    b.ne 0b
    orr x0,x9,x10,lsl #32
    ret
.endm
choice depSel,0,0
choice depInc,1,0
choice depAdc,2,0
choice depBr,3,0
choice depRev,4,0
choice depSet,5,0
choice indSel,0,1
choice indInc,1,1
choice indAdc,2,1
choice indBr,3,1
