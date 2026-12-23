// Decode count one/two-byte unsigned LEB128 values from x1 (one padded byte).
// Return sum and consumed byte count via aggregate in x0,x1.
.text
.macro decoder name mode unroll
.p2align 7
.global _\name
_\name:
    mov x2,x1
    mov x10,#0
0:
    .rept \unroll
        ldrh w7,[x1]
        add x12,x1,#1
    .if \mode == 0
        add x13,x1,#2
        tst w7,#128
        csel x1,x12,x13,eq
    .elseif \mode == 1
        tst w7,#128
        csinc x1,x12,x12,eq
    .elseif \mode == 2
        ubfx x8,x7,#7,#1
        add x1,x12,x8
    .elseif \mode == 3
        mov x1,x12
        tbz w7,#7,1f
        add x1,x1,#1
1:
    .elseif \mode == 4
        and w11,w7,#255
        cmp w11,#128
        adc x1,x12,xzr
    .else
        add x13,x1,#2
        tst w7,#128
        csel x1,x13,x12,ne
    .endif
        ubfx w8,w7,#8,#7
        sbfx w9,w7,#7,#1
        and w8,w8,w9
        and w7,w7,#127
        add w7,w7,w8,lsl #7
        add x10,x10,x7
    .endr
    subs x0,x0,#\unroll
    b.ne 0b
    mov x0,x10
    sub x1,x1,x2
    ret
.endm
decoder sel1,0,1
decoder sel2,0,2
decoder sel4,0,4
decoder inc1,1,1
decoder inc2,1,2
decoder inc4,1,4
decoder bit1,2,1
decoder bit2,2,2
decoder bit4,2,4
decoder br1,3,1
decoder br2,3,2
decoder br4,3,4
decoder adc1,4,1
decoder adc2,4,2
decoder adc4,4,4
decoder rev1,5,1
decoder rev2,5,2
decoder rev4,5,4
