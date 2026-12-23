// One to three byte ULEB128 values, padded by three bytes. Return checksum
// and consumed byte count. "key" assumes even positions fit one byte.
.text
.macro item mode
    .if \mode == 4
        ldrb w7,[x1],#1
        add x10,x10,x7
    .else
        ldr w7,[x1]
        .if \mode == 0
            add x12,x1,#1
            add x13,x1,#2
            add x14,x1,#3
            and w16,w7,w15
            cmp w16,w15
            csel x13,x14,x13,eq
            tst w7,#128
            csel x1,x13,x12,ne
        .elseif \mode == 1
            add x12,x1,#1
            and w16,w7,w15
            tst w7,#128
            cinc x12,x12,ne
            cmp w16,w15
            cinc x1,x12,eq
        .elseif \mode == 2
            add x12,x1,#1
            and w16,w7,w7,lsr #8
            ubfx x13,x7,#7,#1
            ubfx x14,x16,#7,#1
            add x12,x12,x13
            add x1,x12,x14
        .elseif \mode == 3
            add x1,x1,#1
            tbz w7,#7,1f
            add x1,x1,#1
            tbz w7,#15,1f
            add x1,x1,#1
1:
        .endif
        sbfx w8,w7,#7,#1
        sbfx w9,w7,#15,#1
        and w9,w9,w8
        ubfx w11,w7,#8,#7
        ubfx w17,w7,#16,#7
        and w11,w11,w8
        and w17,w17,w9
        and w7,w7,#127
        add w7,w7,w11,lsl #7
        add w7,w7,w17,lsl #14
        add x10,x10,x7
    .endif
.endm
.macro decode func mode k
.p2align 7
.global _\func
_\func:
    mov x2,x1
    mov x10,#0
    mov w15,#0x8080
0:
    .if \k == 0
        item 4
        item \mode
        subs x0,x0,#2
    .else
        .rept \k
            item \mode
        .endr
        subs x0,x0,#\k
    .endif
    b.ne 0b
    mov x0,x10
    sub x1,x1,x2
    ret
.endm
decode sel1,0,1
decode sel2,0,2
decode sel4,0,4
decode inc1,1,1
decode inc2,1,2
decode inc4,1,4
decode bit1,2,1
decode bit2,2,2
decode bit4,2,4
decode br1,3,1
decode br2,3,2
decode br4,3,4
decode keySel,0,0
decode keyInc,1,0
decode keyBit,2,0
decode keyBr,3,0
