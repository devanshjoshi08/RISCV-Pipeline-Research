# Assemble as a ROM overlay. Keep the addresses of all benchmark instructions.
.section .text
.org 0x1004
exit:
.org 0x1008
entry:
.org 0x1010
    j loop_test
.org 0x1c00
loop_test:
    add s10,s10,a0
    addi s11,s11,1
    li t0,PASSES
    blt s11,t0,entry
    j exit
