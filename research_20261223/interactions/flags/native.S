// AArch64 user-mode functional and latency controls. Each mode fixes its
// architectural output for the full recurrence for both w1 = 0 and 2.
.text
.macro chain name kind literal consumer
.p2align 6
.global _\name
_\name:
    mov w2,#1
    mov w3,#5
    mov w4,#11
    mov w5,#3
    mov w6,#-22
    mov w7,#11
0:
    .rept 12
        madd w7,w7,w5,w6
    .endr
    .if \kind == 0
        cmp w1,w2
        ccmp w3,w7,#\literal,hi
    .elseif \kind == 1
        cmp w3,w7
        ccmp w1,w2,#\literal,hi
    .else
        cmp w3,w4
        ccmp w1,w2,#\literal,hi
    .endif
    .if \consumer == 0
        csel w7,w4,w3,ls
    .else
        adc w7,w4,wzr
    .endif
    subs w0,w0,#1
    b.ne 0b
    mov w0,w7
    ret
.endm
chain dataSel,0,8,0
chain oldSel,1,8,0
chain projSel,1,4,0
chain freeSel,2,4,0
chain dataAdc,0,8,1
chain oldAdc,1,8,1
chain projAdc,1,4,1
chain freeAdc,2,4,1

// x1 is a local array of w8 values zero or two. All forms count twos.
// Early direction is statically sufficient for neither, one or both.
// The multiply chain is present in every kernel.
.macro branches name kind
.p2align 7
.global _\name
_\name:
    mov w3,#0
    mov w4,#1
    mov w5,#3
    mov w6,#-2
0:
    ldrb w8,[x1],#1
    mov w7,#1
    .rept 12
        madd w7,w7,w5,w6
    .endr
    .if \kind == 0
        cmp w7,#0
        ccmp w8,w7,#4,hi
    .elseif \kind == 1
        cmp w7,#0
        ccmp w8,wzr,#4,hi
    .elseif \kind == 2
        cmp w7,#0
        ccmp w8,wzr,#2,hi
    .elseif \kind == 3
        cmp w8,#0
        ccmp w7,wzr,#4,hi
    .elseif \kind == 4
        cmp w8,#0
        ccmp wzr,w7,#2,ls
    .else
        cmp w4,#0
        ccmp w8,wzr,#4,hi
    .endif
    b.ls 1f
    add w3,w3,#1
1:
    subs w0,w0,#1
    b.ne 0b
    mov w0,w3
    ret
.endm
branches lateBoth,0
branches projectZero,1
branches projectTwo,2
branches guardZero,3
branches guardTwo,4
branches freeBoth,5
