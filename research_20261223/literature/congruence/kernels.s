.intel_syntax noprefix
.text
.macro CASE n
.balign 16
.global \n
.type \n, @function
\n:
.endm
.macro ENDCASE n
.size \n, .-\n
.endm
# BT only supplies CF. ZF comes from TEST.
CASE bt_jz
    mov ecx, 12
    mov eax, 7
.Lbt:
    test ecx, 1
    bt rax, 0
    jz .Lbt_skip
    nop
.Lbt_skip:
    dec ecx
    jnz .Lbt
ENDCASE bt_jz

# Same ZF hazard without a misleading candidate write to ECX.
CASE bt_empty
    mov ecx, 12
    mov eax, 7
.Lbt2:
    test rcx, 1
    bt rax, 0
    jz .Lbt2_skip
    nop
.Lbt2_skip:
    dec rcx
    jnz .Lbt2
ENDCASE bt_empty

# Identical BT, branch based on the actually produced CF.
CASE bt_jc
    mov ecx, 12
    mov eax, 7
.Lbtc:
    test ecx, 1
    bt rax, 0
    jc .Lbtc_skip
    nop
.Lbtc_skip:
    dec ecx
    jnz .Lbtc
ENDCASE bt_jc

# Old AL really does change RAX. CMP produces ZF.
CASE cmp_true
    mov ecx, 12
    mov eax, 0
.Lcmp:
    mov al, cl
    and al, 1
    cmp rax, 0
    jz .Lcmp_skip
    nop
.Lcmp_skip:
    dec rcx
    jnz .Lcmp
ENDCASE cmp_true

# AH is disjoint from AL. CMP changes only with CH writes.
CASE high_true
    mov edx, 12
    mov ecx, 0
.Lhi:
    mov ch, dl
    and ch, 1
    mov al, dl
    cmp cx, 0
    jz .Lhi_skip
    nop
.Lhi_skip:
    dec rdx
    jnz .Lhi
ENDCASE high_true

# Two levels of deterministic address computation from AL.
CASE lea_true
    mov ecx, 12
    mov eax, 0x400000
.Llea:
    mov al, cl
    lea rdx, [rax+32]
    mov rdi, rdx
    mov r8, [rdi]
    dec rcx
    jnz .Llea
ENDCASE lea_true

# A conditional destination. BSF with zero source has undefined destination.
CASE bsf_zero
    mov ecx, 12
    mov eax, 0
.Lbsf:
    mov rdi, rcx
    bsf rdi, rax
    mov r8, [rdi+0x400000]
    dec ecx
    jnz .Lbsf
ENDCASE bsf_zero

CASE bsf_nonzero
    mov ecx, 12
    mov eax, 1
.Lbsfn:
    mov rdi, rcx
    bsf rdi, rax
    mov r8, [rdi+0x400000]
    dec ecx
    jnz .Lbsfn
ENDCASE bsf_nonzero
