	.build_version macos, 26, 0	sdk_version 26, 5
	.section	__TEXT,__literal16,16byte_literals
	.p2align	4, 0x0                          ; -- Begin function main
lCPI0_0:
	.long	29                              ; 0x1d
	.long	37                              ; 0x25
	.long	34                              ; 0x22
	.long	52                              ; 0x34
lCPI0_2:
	.long	0                               ; 0x0
	.long	1                               ; 0x1
	.long	2                               ; 0x2
	.long	3                               ; 0x3
lCPI0_3:
	.quad	64                              ; 0x40
	.quad	32                              ; 0x20
lCPI0_4:
	.quad	4294967296                      ; 0x100000000
	.quad	0                               ; 0x0
	.section	__TEXT,__literal8,8byte_literals
	.p2align	3, 0x0
lCPI0_1:
	.long	38                              ; 0x26
	.long	61                              ; 0x3d
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_main
	.p2align	2
_main:                                  ; @main
Lfunc_begin0:
	.cfi_startproc
	.cfi_personality 155, ___gxx_personality_v0
	.cfi_lsda 16, Lexception0
; %bb.0:
	stp	x28, x27, [sp, #-96]!           ; 16-byte Folded Spill
	stp	x26, x25, [sp, #16]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #32]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #48]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #64]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #80]             ; 16-byte Folded Spill
	add	x29, sp, #80
	sub	sp, sp, #3008
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	mov	x19, x1
	mov	x21, x0
	cmp	w0, #3
	b.eq	LBB0_11
; %bb.1:
	cmp	w21, #11
	b.ne	LBB0_160
; %bb.2:
	ldr	x0, [x19, #24]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.lo	LBB0_10
; %bb.3:
	adrp	x8, _chosen@PAGE
	str	w0, [x8, _chosen@PAGEOFF]
	ldr	x0, [x19, #32]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.lo	LBB0_10
; %bb.4:
	adrp	x8, _chosen@PAGE+4
	str	w0, [x8, _chosen@PAGEOFF+4]
	ldr	x0, [x19, #40]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.lo	LBB0_10
; %bb.5:
	adrp	x8, _chosen@PAGE+8
	str	w0, [x8, _chosen@PAGEOFF+8]
	ldr	x0, [x19, #48]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.lo	LBB0_10
; %bb.6:
	adrp	x8, _chosen@PAGE+12
	str	w0, [x8, _chosen@PAGEOFF+12]
	ldr	x0, [x19, #56]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.lo	LBB0_10
; %bb.7:
	adrp	x8, _chosen@PAGE+16
	str	w0, [x8, _chosen@PAGEOFF+16]
	ldr	x0, [x19, #64]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.lo	LBB0_10
; %bb.8:
	adrp	x8, _chosen@PAGE+20
	str	w0, [x8, _chosen@PAGEOFF+20]
	ldr	x0, [x19, #72]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.lo	LBB0_10
; %bb.9:
	adrp	x8, _chosen@PAGE+24
	str	w0, [x8, _chosen@PAGEOFF+24]
	ldr	x0, [x19, #80]
	bl	_atoi
	sub	w8, w0, #160
	cmn	w8, #159
	b.hs	LBB0_12
LBB0_10:
	bl	_main.cold.2
LBB0_11:
Lloh0:
	adrp	x8, lCPI0_0@PAGE
Lloh1:
	ldr	q0, [x8, lCPI0_0@PAGEOFF]
Lloh2:
	adrp	x8, _chosen@PAGE
Lloh3:
	add	x8, x8, _chosen@PAGEOFF
	str	q0, [x8]
Lloh4:
	adrp	x9, lCPI0_1@PAGE
Lloh5:
	ldr	d0, [x9, lCPI0_1@PAGEOFF]
	str	d0, [x8, #16]
	mov	w9, #56                         ; =0x38
	str	w9, [x8, #24]
	mov	w0, #103                        ; =0x67
LBB0_12:
	adrp	x8, _chosen@PAGE+28
	str	w0, [x8, _chosen@PAGEOFF+28]
	ldr	x0, [x19, #8]
	bl	_atoi
	mov	x20, x0
	ldr	x0, [x19, #16]
	bl	_atoi
	cmp	w0, #32
	b.hi	LBB0_157
; %bb.13:
	mov	x23, x0
	str	w20, [sp, #360]
	mov	w8, #1                          ; =0x1
	mov	w9, #35173                      ; =0x8965
	movk	w9, #27655, lsl #16
	add	x10, sp, #360
	mov	x11, x20
LBB0_14:                                ; =>This Inner Loop Header: Depth=1
	eor	w11, w11, w11, lsr #30
	madd	w11, w11, w9, w8
	str	w11, [x10, x8, lsl #2]
	add	x8, x8, #1
	cmp	x8, #624
	b.ne	LBB0_14
; %bb.15:
	str	xzr, [sp, #2856]
	mov	w0, #16384                      ; =0x4000
	movk	w0, #4, lsl #16
	bl	__Znwm
	add	x19, x0, #68, lsl #12           ; =278528
	str	x0, [sp, #336]
	str	x19, [sp, #352]
	mov	w1, #16384                      ; =0x4000
	movk	w1, #4, lsl #16
	bl	_bzero
	str	x19, [sp, #344]
Ltmp0:
	mov	w0, #16384                      ; =0x4000
	movk	w0, #4, lsl #16
	bl	__Znwm
Ltmp1:
; %bb.16:
	str	x0, [sp, #184]                  ; 8-byte Folded Spill
	mov	w1, #16384                      ; =0x4000
	movk	w1, #4, lsl #16
	bl	_bzero
Ltmp3:
	mov	w0, #16384                      ; =0x4000
	movk	w0, #4, lsl #16
	bl	__Znwm
Ltmp4:
; %bb.17:
	mov	x22, x0
	str	w23, [sp, #124]                 ; 4-byte Folded Spill
	str	w21, [sp, #236]                 ; 4-byte Folded Spill
	str	x20, [sp, #112]                 ; 8-byte Folded Spill
	mov	w1, #16384                      ; =0x4000
	movk	w1, #4, lsl #16
	bl	_bzero
	mov	x8, #0                          ; =0x0
Lloh6:
	adrp	x9, lCPI0_2@PAGE
Lloh7:
	ldr	q0, [x9, lCPI0_2@PAGEOFF]
	movi.4s	v1, #4
	movi.4s	v2, #8
	movi.4s	v3, #12
	movi.4s	v4, #16
LBB0_18:                                ; =>This Inner Loop Header: Depth=1
	add.4s	v5, v0, v1
	add.4s	v6, v0, v2
	add.4s	v7, v0, v3
	add	x9, x22, x8
	stp	q0, q5, [x9]
	stp	q6, q7, [x9, #32]
	add.4s	v0, v0, v4
	add	x8, x8, #64
	cmp	x8, #4, lsl #12                 ; =16384
	b.ne	LBB0_18
; %bb.19:
	mov	w8, #16380                      ; =0x3ffc
	add	x20, x22, x8
	cmp	x20, x22
	b.ls	LBB0_35
; %bb.20:
	mov	w19, #4096                      ; =0x1000
	add	x23, sp, #360
Lloh8:
	adrp	x8, lCPI0_3@PAGE
Lloh9:
	ldr	q0, [x8, lCPI0_3@PAGEOFF]
	str	q0, [sp, #240]                  ; 16-byte Folded Spill
	mov	w8, #2                          ; =0x2
	dup.2d	v0, x8
	str	q0, [sp, #208]                  ; 16-byte Folded Spill
Lloh10:
	adrp	x8, lCPI0_4@PAGE
Lloh11:
	ldr	q0, [x8, lCPI0_4@PAGEOFF]
	str	q0, [sp, #192]                  ; 16-byte Folded Spill
	mov	w24, #63                        ; =0x3f
	mov	x25, #-1                        ; =0xffffffffffffffff
	mov	w26, #-2147483648               ; =0x80000000
	mov	w27, #-1                        ; =0xffffffff
	mov	x28, x22
	b	LBB0_22
LBB0_21:                                ;   in Loop: Header=BB0_22 Depth=1
	add	x28, x28, #4
	mov	x19, x21
	cmp	x28, x20
	b.hs	LBB0_35
LBB0_22:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB0_31 Depth 2
	subs	x21, x19, #1
	b.eq	LBB0_21
; %bb.23:                               ;   in Loop: Header=BB0_22 Depth=1
	cbz	x19, LBB0_28
; %bb.24:                               ;   in Loop: Header=BB0_22 Depth=1
	clz	x8, x19
	lsl	x9, x19, x8
	tst	x9, #0x7fffffffffffffff
	cinc	x9, x24, ne
	sub	x9, x9, x8
	stp	x23, x9, [x29, #-160]
	add	x8, x9, #31
	lsr	x10, x8, #5
	udiv	w8, w9, w10
	stp	x8, x10, [x29, #-144]
	lsl	x11, x25, x8
	and	x11, x11, #0x100000000
	cmp	w8, #64
	csel	x11, x11, xzr, lo
	stur	x11, [x29, #-120]
	eor	x12, x11, #0x100000000
	udiv	x11, x11, x10
	cmp	x12, x11
	b.ls	LBB0_26
; %bb.25:                               ;   in Loop: Header=BB0_22 Depth=1
	add	x10, x10, #1
	udiv	w8, w9, w10
	stp	x8, x10, [x29, #-144]
	lsl	x11, x25, x8
	and	x11, x11, #0x100000000
	stur	x11, [x29, #-120]
LBB0_26:                                ;   in Loop: Header=BB0_22 Depth=1
	udiv	w11, w9, w10
	msub	w9, w11, w10, w9
	sub	x9, x10, x9
	stur	x9, [x29, #-128]
	cmp	x8, #63
	b.hs	LBB0_29
; %bb.27:                               ;   in Loop: Header=BB0_22 Depth=1
	add	x9, x8, #1
	lsr	x10, x26, x8
	lsl	x9, x10, x9
	stur	x9, [x29, #-112]
	neg	w9, w8
	lsr	w9, w27, w9
	cmp	x8, #0
	csel	w9, wzr, w9, eq
	stur	w9, [x29, #-104]
	mvn	w9, w8
	lsr	w9, w27, w9
	cmp	x8, #31
	csinv	w8, w9, wzr, lo
	b	LBB0_30
LBB0_28:                                ;   in Loop: Header=BB0_22 Depth=1
	stur	x23, [x29, #-160]
	sub	x8, x29, #160
	ldr	q0, [sp, #240]                  ; 16-byte Folded Reload
	stur	q0, [x8, #8]
	ldp	q0, q1, [sp, #192]              ; 32-byte Folded Reload
	stur	q1, [x8, #24]
	stur	q0, [x8, #40]
	movi.2d	v0, #0xffffffffffffffff
	stur	d0, [x29, #-104]
Ltmp9:
	sub	x0, x29, #160
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
Ltmp10:
	b	LBB0_33
LBB0_29:                                ;   in Loop: Header=BB0_22 Depth=1
	stur	xzr, [x29, #-112]
	neg	w9, w8
	mov	w8, #-1                         ; =0xffffffff
	lsr	w9, w8, w9
	stur	w9, [x29, #-104]
LBB0_30:                                ;   in Loop: Header=BB0_22 Depth=1
	stur	w8, [x29, #-100]
LBB0_31:                                ;   Parent Loop BB0_22 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
Ltmp6:
	sub	x0, x29, #160
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
Ltmp7:
; %bb.32:                               ;   in Loop: Header=BB0_31 Depth=2
	cmp	x0, x19
	b.hs	LBB0_31
LBB0_33:                                ;   in Loop: Header=BB0_22 Depth=1
	cbz	x0, LBB0_21
; %bb.34:                               ;   in Loop: Header=BB0_22 Depth=1
	ldr	w8, [x28]
	ldr	w9, [x28, x0, lsl #2]
	str	w9, [x28]
	str	w8, [x28, x0, lsl #2]
	b	LBB0_21
LBB0_35:
	mov	x8, #0                          ; =0x0
	add	x20, x22, #4, lsl #12           ; =16384
	ldr	x9, [sp, #336]
	ldr	x13, [sp, #184]                 ; 8-byte Folded Reload
LBB0_36:                                ; =>This Inner Loop Header: Depth=1
	add	x10, x22, x8, lsl #2
	ldp	w12, w11, [x10]
	str	w11, [x9, x12, lsl #2]
	ldr	w10, [x10]
	str	w8, [x13, x10, lsl #2]
	add	x8, x8, #1
	cmp	x8, #4095
	b.ne	LBB0_36
; %bb.37:
	mov	x8, #0                          ; =0x0
	ldr	w10, [x22]
	ldr	w11, [x22, #16380]
	str	w10, [x9, x11, lsl #2]
	ldr	w9, [x22, #16380]
	mov	w10, #4095                      ; =0xfff
	str	w10, [x13, x9, lsl #2]
Lloh12:
	adrp	x9, lCPI0_2@PAGE
Lloh13:
	ldr	q0, [x9, lCPI0_2@PAGEOFF]
	movi.4s	v1, #16, lsl #8
	mov	w9, #4100                       ; =0x1004
	dup.4s	v2, w9
	mov	w9, #4104                       ; =0x1008
	dup.4s	v3, w9
	mov	w9, #4108                       ; =0x100c
	dup.4s	v4, w9
	movi.4s	v5, #16
	mov	w10, #16384                     ; =0x4000
	movk	w10, #4, lsl #16
LBB0_38:                                ; =>This Inner Loop Header: Depth=1
	add	x9, x20, x8
	add.4s	v6, v0, v1
	add.4s	v7, v0, v2
	add.4s	v16, v0, v3
	add.4s	v17, v0, v4
	stp	q6, q7, [x9]
	stp	q16, q17, [x9, #32]
	add.4s	v0, v0, v5
	add	x8, x8, #64
	cmp	x8, #64, lsl #12                ; =262144
	b.ne	LBB0_38
; %bb.39:
	add	x8, x22, x10
	sub	x19, x8, #4
	cmp	x19, x20
	b.ls	LBB0_55
; %bb.40:
	mov	w28, #65536                     ; =0x10000
	add	x21, sp, #360
Lloh14:
	adrp	x8, lCPI0_3@PAGE
Lloh15:
	ldr	q0, [x8, lCPI0_3@PAGEOFF]
	str	q0, [sp, #240]                  ; 16-byte Folded Spill
	mov	w8, #2                          ; =0x2
	dup.2d	v0, x8
	str	q0, [sp, #208]                  ; 16-byte Folded Spill
Lloh16:
	adrp	x8, lCPI0_4@PAGE
Lloh17:
	ldr	q0, [x8, lCPI0_4@PAGEOFF]
	str	q0, [sp, #192]                  ; 16-byte Folded Spill
	mov	w23, #63                        ; =0x3f
	mov	x24, #-1                        ; =0xffffffffffffffff
	mov	w26, #-1                        ; =0xffffffff
	mov	x27, x20
	b	LBB0_42
LBB0_41:                                ;   in Loop: Header=BB0_42 Depth=1
	add	x27, x27, #4
	mov	x28, x25
	cmp	x27, x19
	b.hs	LBB0_55
LBB0_42:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB0_51 Depth 2
	subs	x25, x28, #1
	b.eq	LBB0_41
; %bb.43:                               ;   in Loop: Header=BB0_42 Depth=1
	cbz	x28, LBB0_48
; %bb.44:                               ;   in Loop: Header=BB0_42 Depth=1
	clz	x8, x28
	lsl	x9, x28, x8
	tst	x9, #0x7fffffffffffffff
	cinc	x9, x23, ne
	sub	x9, x9, x8
	stp	x21, x9, [x29, #-160]
	add	x8, x9, #31
	lsr	x10, x8, #5
	udiv	w8, w9, w10
	stp	x8, x10, [x29, #-144]
	lsl	x11, x24, x8
	and	x11, x11, #0x100000000
	cmp	w8, #64
	csel	x11, x11, xzr, lo
	stur	x11, [x29, #-120]
	eor	x12, x11, #0x100000000
	udiv	x11, x11, x10
	cmp	x12, x11
	b.ls	LBB0_46
; %bb.45:                               ;   in Loop: Header=BB0_42 Depth=1
	add	x10, x10, #1
	udiv	w8, w9, w10
	stp	x8, x10, [x29, #-144]
	lsl	x11, x24, x8
	and	x11, x11, #0x100000000
	stur	x11, [x29, #-120]
LBB0_46:                                ;   in Loop: Header=BB0_42 Depth=1
	udiv	w11, w9, w10
	msub	w9, w11, w10, w9
	sub	x9, x10, x9
	stur	x9, [x29, #-128]
	cmp	x8, #63
	b.hs	LBB0_49
; %bb.47:                               ;   in Loop: Header=BB0_42 Depth=1
	add	x9, x8, #1
	mov	w10, #-2147483648               ; =0x80000000
	lsr	x10, x10, x8
	lsl	x9, x10, x9
	stur	x9, [x29, #-112]
	neg	w9, w8
	lsr	w9, w26, w9
	cmp	x8, #0
	csel	w9, wzr, w9, eq
	stur	w9, [x29, #-104]
	mvn	w9, w8
	lsr	w9, w26, w9
	cmp	x8, #31
	csinv	w8, w9, wzr, lo
	b	LBB0_50
LBB0_48:                                ;   in Loop: Header=BB0_42 Depth=1
	stur	x21, [x29, #-160]
	sub	x8, x29, #160
	ldr	q0, [sp, #240]                  ; 16-byte Folded Reload
	stur	q0, [x8, #8]
	ldp	q0, q1, [sp, #192]              ; 32-byte Folded Reload
	stur	q1, [x8, #24]
	stur	q0, [x8, #40]
	movi.2d	v0, #0xffffffffffffffff
	stur	d0, [x29, #-104]
Ltmp15:
	sub	x0, x29, #160
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
Ltmp16:
	b	LBB0_53
LBB0_49:                                ;   in Loop: Header=BB0_42 Depth=1
	stur	xzr, [x29, #-112]
	neg	w9, w8
	mov	w8, #-1                         ; =0xffffffff
	lsr	w9, w8, w9
	stur	w9, [x29, #-104]
LBB0_50:                                ;   in Loop: Header=BB0_42 Depth=1
	stur	w8, [x29, #-100]
LBB0_51:                                ;   Parent Loop BB0_42 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
Ltmp12:
	sub	x0, x29, #160
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
Ltmp13:
; %bb.52:                               ;   in Loop: Header=BB0_51 Depth=2
	cmp	x0, x28
	b.hs	LBB0_51
LBB0_53:                                ;   in Loop: Header=BB0_42 Depth=1
	cbz	x0, LBB0_41
; %bb.54:                               ;   in Loop: Header=BB0_42 Depth=1
	ldr	w8, [x27]
	ldr	w9, [x27, x0, lsl #2]
	str	w9, [x27]
	str	w8, [x27, x0, lsl #2]
	b	LBB0_41
LBB0_55:
	mov	x9, #0                          ; =0x0
	ldr	x8, [sp, #336]
	mov	w10, #65535                     ; =0xffff
	ldr	x14, [sp, #184]                 ; 8-byte Folded Reload
LBB0_56:                                ; =>This Inner Loop Header: Depth=1
	add	x11, x20, x9, lsl #2
	ldp	w13, w12, [x11]
	str	w12, [x8, x13, lsl #2]
	ldr	w11, [x11]
	str	w9, [x14, x11, lsl #2]
	add	x9, x9, #1
	cmp	x9, x10
	b.ne	LBB0_56
; %bb.57:
	mov	w27, #-272236544                ; =0xefc60000
	ldr	w9, [x20]
	mov	w10, #262140                    ; =0x3fffc
	ldr	w11, [x20, x10]
	str	w9, [x8, x11, lsl #2]
	ldr	w8, [x20, x10]
	mov	w9, #65535                      ; =0xffff
	str	w9, [x14, x8, lsl #2]
	stp	xzr, xzr, [sp, #312]
	str	xzr, [sp, #328]
	add	x8, sp, #312
	stur	x8, [x29, #-160]
	sturb	wzr, [x29, #-152]
	str	x22, [sp, #240]                 ; 8-byte Folded Spill
	ldr	w8, [sp, #124]                  ; 4-byte Folded Reload
	cbz	w8, LBB0_127
; %bb.58:
	mov	w20, w8
	add	x8, x20, x20, lsl #3
	lsl	x25, x8, #4
Ltmp18:
	mov	x0, x25
	bl	__Znwm
Ltmp19:
; %bb.59:
	mov	x26, x0
	mov	w8, #144                        ; =0x90
	umaddl	x9, w20, w8, x0
	str	x0, [sp, #312]
	str	x9, [sp, #328]
	sub	x9, x25, #144
	mov	x10, #58255                     ; =0xe38f
	movk	x10, #36408, lsl #16
	movk	x10, #14563, lsl #32
	movk	x10, #58254, lsl #48
	umulh	x9, x9, x10
	lsr	x9, x9, #7
	mov	x10, #144                       ; =0x90
	madd	x25, x9, x8, x10
	mov	x1, x25
	bl	_bzero
	add	x8, x26, x25
	str	x8, [sp, #320]
	add	x8, x20, x20, lsl #1
	lsl	x25, x8, #7
Ltmp21:
	mov	x0, x25
	bl	__Znwm
Ltmp22:
; %bb.60:
	mov	x19, x0
	sub	x8, x25, #384
	mov	x9, #-6148914691236517206       ; =0xaaaaaaaaaaaaaaaa
	movk	x9, #43691
	umulh	x8, x8, x9
	lsr	x8, x8, #8
	mov	w10, #384                       ; =0x180
	mov	x9, #384                        ; =0x180
	madd	x1, x8, x10, x9
	bl	_bzero
	mov	x1, #0                          ; =0x0
	mov	w2, #24                         ; =0x18
	mov	w3, #256                        ; =0x100
	mov	w4, #43691                      ; =0xaaab
	mov	w5, #624                        ; =0x270
	add	x6, sp, #360
	mov	w7, #397                        ; =0x18d
	mov	x25, #-227                      ; =0xffffffffffffff1d
	mov	w30, #52429                     ; =0xcccd
	movk	w30, #52428, lsl #16
	ldr	w26, [sp, #236]                 ; 4-byte Folded Reload
	str	x19, [sp, #152]                 ; 8-byte Folded Spill
	str	x20, [sp, #128]                 ; 8-byte Folded Spill
	b	LBB0_62
LBB0_61:                                ;   in Loop: Header=BB0_62 Depth=1
	add	x1, x1, #1
	cmp	x1, x20
	b.eq	LBB0_85
LBB0_62:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB0_64 Depth 2
                                        ;       Child Loop BB0_66 Depth 3
                                        ;     Child Loop BB0_76 Depth 2
                                        ;       Child Loop BB0_78 Depth 3
                                        ;       Child Loop BB0_80 Depth 3
                                        ;       Child Loop BB0_82 Depth 3
                                        ;       Child Loop BB0_84 Depth 3
	mov	x16, #0                         ; =0x0
	ldr	x8, [sp, #312]
	str	x1, [sp, #160]                  ; 8-byte Folded Spill
	mov	w9, #144                        ; =0x90
	madd	x21, x1, x9, x8
	str	x21, [sp, #192]                 ; 8-byte Folded Spill
	b	LBB0_64
LBB0_63:                                ;   in Loop: Header=BB0_64 Depth=2
	add	x16, x16, #1
	cmp	x16, #6
	mov	w2, #24                         ; =0x18
	ldr	x21, [sp, #192]                 ; 8-byte Folded Reload
	b.eq	LBB0_73
LBB0_64:                                ;   Parent Loop BB0_62 Depth=1
                                        ; =>  This Loop Header: Depth=2
                                        ;       Child Loop BB0_66 Depth 3
	mov	w19, #0                         ; =0x0
	madd	x17, x16, x2, x21
	ldr	x23, [x17, #8]
	str	x16, [sp, #208]                 ; 8-byte Folded Spill
	b	LBB0_66
LBB0_65:                                ;   in Loop: Header=BB0_66 Depth=3
	stp	w24, w28, [x23]
	str	w21, [x23, #8]
	add	x23, x23, #12
	str	x23, [x17, #8]
	add	w19, w19, #1
	cmp	w19, #1792
	b.eq	LBB0_63
LBB0_66:                                ;   Parent Loop BB0_62 Depth=1
                                        ;     Parent Loop BB0_64 Depth=2
                                        ; =>    This Inner Loop Header: Depth=3
	mul	w8, w19, w4
	ubfx	w9, w8, #23, #1
	sturb	w9, [x29, #-158]
	ldr	x9, [sp, #2856]
	add	x10, x9, #1
	lsr	x11, x10, #4
	mov	x15, #3361                      ; =0xd21
	movk	x15, #8402, lsl #16
	movk	x15, #53773, lsl #32
	movk	x15, #3360, lsl #48
	umulh	x11, x11, x15
	lsr	x11, x11, #1
	msub	x10, x11, x5, x10
	ldr	w11, [x6, x9, lsl #2]
	ldr	w12, [x6, x10, lsl #2]
	and	w11, w11, #0x80000000
	and	w13, w12, #0x7ffffffe
	orr	w11, w13, w11
	add	x13, x9, #397
	lsr	x14, x13, #4
	umulh	x14, x14, x15
	lsr	x14, x14, #1
	msub	x13, x14, x5, x13
	sturh	w3, [x29, #-160]
	ubfx	w8, w8, #19, #1
	ldr	w13, [x6, x13, lsl #2]
	tst	w12, #0x1
	mov	w15, #45279                     ; =0xb0df
	movk	w15, #39176, lsl #16
	csel	w12, w15, wzr, ne
	eor	w12, w12, w13
	eor	w11, w12, w11, lsr #1
	str	w11, [x6, x9, lsl #2]
	sturb	w8, [x29, #-157]
	eor	w8, w11, w11, lsr #11
	mov	w14, #22144                     ; =0x5680
	movk	w14, #40236, lsl #16
	and	w9, w14, w8, lsl #7
	eor	w9, w9, w8
	eor	w9, w9, w9, lsl #15
	eor	w8, w8, w9, lsr #18
	and	w8, w8, #0x1
	subs	x9, x10, #623
	csinc	x9, x9, x10, hs
	ldr	w11, [x6, x10, lsl #2]
	and	w11, w11, #0x80000000
	ldr	w12, [x6, x9, lsl #2]
	and	w13, w12, #0x7ffffffe
	orr	w11, w13, w11
	cmp	x10, #227
	csel	x13, x7, x25, lo
	add	x13, x13, x10
	ldr	w13, [x6, x13, lsl #2]
	tst	w12, #0x1
	csel	w12, w15, wzr, ne
	eor	w12, w12, w13
	eor	w11, w12, w11, lsr #1
	str	w11, [x6, x10, lsl #2]
	eor	w10, w11, w11, lsr #11
	and	w11, w14, w10, lsl #7
	eor	w10, w11, w10
	and	w11, w27, w10, lsl #15
	eor	w10, w11, w10
	eor	w10, w10, w10, lsr #18
	mul	w10, w10, w30
	ror	w10, w10, #1
	sturb	w8, [x29, #-156]
	mov	w8, #39322                      ; =0x999a
	movk	w8, #6553, lsl #16
	cmp	w10, w8
	cset	w8, lo
	sturb	w8, [x29, #-155]
	sub	x8, x29, #160
	ldrb	w21, [x8, x16]
	str	x9, [sp, #2856]
	cmp	w21, #0
	mov	w8, #4095                       ; =0xfff
	mov	w9, #65535                      ; =0xffff
	csel	w24, w9, w8, ne
	mov	w8, #4096                       ; =0x1000
	csel	w28, w8, wzr, ne
	ldr	x8, [x17, #16]
	cmp	x23, x8
	b.lo	LBB0_65
; %bb.67:                               ;   in Loop: Header=BB0_66 Depth=3
	ldr	x25, [x17]
	sub	x26, x23, x25
	asr	x9, x26, #2
	mov	x10, #-6148914691236517206      ; =0xaaaaaaaaaaaaaaaa
	movk	x10, #43691
	mov	x11, #1                         ; =0x1
	madd	x9, x9, x10, x11
	mov	x11, #6148914691236517205       ; =0x5555555555555555
	movk	x11, #5461, lsl #48
	cmp	x9, x11
	b.hi	LBB0_155
; %bb.68:                               ;   in Loop: Header=BB0_66 Depth=3
	sub	x8, x8, x25
	asr	x8, x8, #2
	mul	x8, x8, x10
	lsl	x10, x8, #1
	cmp	x10, x9
	csel	x9, x10, x9, hi
	mov	x10, #-6148914691236517206      ; =0xaaaaaaaaaaaaaaaa
	movk	x10, #2730, lsl #48
	cmp	x8, x10
	csel	x23, x9, x11, lo
	cmp	x23, x11
	b.hi	LBB0_156
; %bb.69:                               ;   in Loop: Header=BB0_66 Depth=3
	mov	x20, x22
	mov	x22, x17
	add	x8, x23, x23, lsl #1
	lsl	x0, x8, #2
Ltmp24:
	bl	__Znwm
Ltmp25:
; %bb.70:                               ;   in Loop: Header=BB0_66 Depth=3
	mov	x27, x0
	add	x8, x0, x26
	mov	w9, #12                         ; =0xc
	madd	x20, x23, x9, x0
	stp	w24, w28, [x8]
	str	w21, [x8, #8]
	add	x23, x8, #12
	mov	x1, x25
	mov	x2, x26
	bl	_memcpy
	stp	x27, x23, [x22]
	str	x20, [x22, #16]
	cbz	x25, LBB0_72
; %bb.71:                               ;   in Loop: Header=BB0_66 Depth=3
	mov	x0, x25
	bl	__ZdlPv
LBB0_72:                                ;   in Loop: Header=BB0_66 Depth=3
	mov	x17, x22
	ldr	x22, [sp, #240]                 ; 8-byte Folded Reload
	ldr	w26, [sp, #236]                 ; 4-byte Folded Reload
	mov	w27, #-272236544                ; =0xefc60000
	mov	w3, #256                        ; =0x100
	mov	w4, #43691                      ; =0xaaab
	mov	w5, #624                        ; =0x270
	add	x6, sp, #360
	mov	w7, #397                        ; =0x18d
	mov	x25, #-227                      ; =0xffffffffffffff1d
	mov	w30, #52429                     ; =0xcccd
	movk	w30, #52428, lsl #16
	ldr	x16, [sp, #208]                 ; 8-byte Folded Reload
	str	x23, [x17, #8]
	add	w19, w19, #1
	cmp	w19, #1792
	b.ne	LBB0_66
	b	LBB0_63
LBB0_73:                                ;   in Loop: Header=BB0_62 Depth=1
	mov	x8, #0                          ; =0x0
	ldp	x19, x1, [sp, #152]             ; 16-byte Folded Reload
	mov	w9, #384                        ; =0x180
	madd	x9, x1, x9, x19
	ldr	x20, [sp, #128]                 ; 8-byte Folded Reload
	b	LBB0_76
LBB0_74:                                ;   in Loop: Header=BB0_76 Depth=2
	mov	x13, #0                         ; =0x0
	mov	w14, #0                         ; =0x0
	str	xzr, [x10]
	str	wzr, [x10, #8]
	str	xzr, [x10, #16]
	str	wzr, [x10, #24]
	str	xzr, [x10, #32]
	str	wzr, [x10, #40]
LBB0_75:                                ;   in Loop: Header=BB0_76 Depth=2
	str	x13, [x10, #48]
	str	w14, [x10, #56]
	add	x8, x8, #1
	cmp	x8, #6
	b.eq	LBB0_61
LBB0_76:                                ;   Parent Loop BB0_62 Depth=1
                                        ; =>  This Loop Header: Depth=2
                                        ;       Child Loop BB0_78 Depth 3
                                        ;       Child Loop BB0_80 Depth 3
                                        ;       Child Loop BB0_82 Depth 3
                                        ;       Child Loop BB0_84 Depth 3
	madd	x10, x8, x2, x21
	ldp	x11, x12, [x10]
	add	x10, x9, x8, lsl #6
	cmp	x11, x12
	b.eq	LBB0_74
; %bb.77:                               ;   in Loop: Header=BB0_76 Depth=2
	mov	w16, #0                         ; =0x0
	mov	x15, #0                         ; =0x0
	mov	x13, x11
	ldr	x0, [sp, #184]                  ; 8-byte Folded Reload
LBB0_78:                                ;   Parent Loop BB0_62 Depth=1
                                        ;     Parent Loop BB0_76 Depth=2
                                        ; =>    This Inner Loop Header: Depth=3
	ldp	w14, w17, [x13], #12
	and	w16, w14, w16
	add	w16, w17, w16
	ldr	w16, [x0, w16, uxtw #2]
	add	w16, w16, #24
	and	w14, w16, w14
	add	w14, w14, w17
	ldr	w14, [x22, w14, uxtw #2]
	add	w16, w14, #41
	add	x15, x15, x14
	cmp	x13, x12
	b.ne	LBB0_78
; %bb.79:                               ;   in Loop: Header=BB0_76 Depth=2
	mov	w14, #0                         ; =0x0
	mov	x13, #0                         ; =0x0
	str	x15, [x10]
	str	w16, [x10, #8]
	mov	x15, x11
LBB0_80:                                ;   Parent Loop BB0_62 Depth=1
                                        ;     Parent Loop BB0_76 Depth=2
                                        ; =>    This Inner Loop Header: Depth=3
	ldp	w16, w17, [x15], #12
	and	w14, w16, w14
	add	w14, w17, w14
	ldr	w14, [x0, w14, uxtw #2]
	add	w14, w14, #44
	and	w14, w14, w16
	add	w14, w14, w17
	ldr	w16, [x22, w14, uxtw #2]
	add	w14, w16, #41
	add	x13, x13, x16
	cmp	x15, x12
	b.ne	LBB0_80
; %bb.81:                               ;   in Loop: Header=BB0_76 Depth=2
	mov	w16, #0                         ; =0x0
	mov	x15, #0                         ; =0x0
	str	x13, [x10, #16]
	str	w14, [x10, #24]
	mov	x13, x11
LBB0_82:                                ;   Parent Loop BB0_62 Depth=1
                                        ;     Parent Loop BB0_76 Depth=2
                                        ; =>    This Inner Loop Header: Depth=3
	ldp	w14, w17, [x13], #12
	and	w16, w14, w16
	add	w16, w17, w16
	ldr	w16, [x0, w16, uxtw #2]
	add	w16, w16, #56
	and	w14, w16, w14
	add	w14, w14, w17
	ldr	w14, [x22, w14, uxtw #2]
	add	w16, w14, #41
	add	x15, x15, x14
	cmp	x13, x12
	b.ne	LBB0_82
; %bb.83:                               ;   in Loop: Header=BB0_76 Depth=2
	mov	w14, #0                         ; =0x0
	mov	x13, #0                         ; =0x0
	str	x15, [x10, #32]
	str	w16, [x10, #40]
LBB0_84:                                ;   Parent Loop BB0_62 Depth=1
                                        ;     Parent Loop BB0_76 Depth=2
                                        ; =>    This Inner Loop Header: Depth=3
	ldp	w15, w16, [x11], #12
	and	w14, w15, w14
	add	w14, w16, w14
	ldr	w14, [x0, w14, uxtw #2]
	add	w14, w14, #112
	and	w14, w14, w15
	add	w14, w14, w16
	ldr	w15, [x22, w14, uxtw #2]
	add	w14, w15, #41
	add	x13, x13, x15
	cmp	x11, x12
	b.ne	LBB0_84
	b	LBB0_75
LBB0_85:
	mov	w21, #0                         ; =0x0
	mov	x23, #9362                      ; =0x2492
	movk	x23, #37449, lsl #16
	movk	x23, #18724, lsl #32
	movk	x23, #1170, lsl #48
	stp	xzr, xzr, [sp, #288]
	mov	w8, #2                          ; =0x2
	str	xzr, [sp, #304]
Lloh18:
	adrp	x9, lCPI0_3@PAGE
Lloh19:
	ldr	q0, [x9, lCPI0_3@PAGEOFF]
	str	q0, [sp, #192]                  ; 16-byte Folded Spill
	dup.2d	v0, x8
	str	q0, [sp, #160]                  ; 16-byte Folded Spill
Lloh20:
	adrp	x8, lCPI0_4@PAGE
Lloh21:
	ldr	q0, [x8, lCPI0_4@PAGEOFF]
	str	q0, [sp, #128]                  ; 16-byte Folded Spill
	b	LBB0_87
LBB0_86:                                ;   in Loop: Header=BB0_87 Depth=1
	add	w21, w21, #1
	ldr	w8, [sp, #124]                  ; 4-byte Folded Reload
	cmp	w21, w8
	b.eq	LBB0_128
LBB0_87:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB0_89 Depth 2
                                        ;       Child Loop BB0_91 Depth 3
                                        ;         Child Loop BB0_95 Depth 4
                                        ;     Child Loop BB0_114 Depth 2
                                        ;       Child Loop BB0_123 Depth 3
	mov	w24, #0                         ; =0x0
	ldp	x8, x20, [sp, #288]
	sub	x8, x20, x8
	str	x8, [sp, #208]                  ; 8-byte Folded Spill
	b	LBB0_89
LBB0_88:                                ;   in Loop: Header=BB0_89 Depth=2
	add	w24, w24, #1
	cmp	w24, #6
	b.eq	LBB0_110
LBB0_89:                                ;   Parent Loop BB0_87 Depth=1
                                        ; =>  This Loop Header: Depth=2
                                        ;       Child Loop BB0_91 Depth 3
                                        ;         Child Loop BB0_95 Depth 4
	mov	w19, #0                         ; =0x0
	b	LBB0_91
LBB0_90:                                ;   in Loop: Header=BB0_91 Depth=3
	add	w19, w19, #1
	cmp	w19, #4
	b.eq	LBB0_88
LBB0_91:                                ;   Parent Loop BB0_87 Depth=1
                                        ;     Parent Loop BB0_89 Depth=2
                                        ; =>    This Loop Header: Depth=3
                                        ;         Child Loop BB0_95 Depth 4
	mov	w28, #0                         ; =0x0
	b	LBB0_95
LBB0_92:                                ;   in Loop: Header=BB0_95 Depth=4
	stp	w21, w24, [x20]
	stp	w19, w28, [x20, #8]
	movi.2d	v0, #0000000000000000
	stp	q0, q0, [x20, #16]
	str	xzr, [x20, #48]
	add	x20, x20, #56
LBB0_93:                                ;   in Loop: Header=BB0_95 Depth=4
	str	x20, [sp, #296]
LBB0_94:                                ;   in Loop: Header=BB0_95 Depth=4
	add	w28, w28, #1
	cmp	w28, #20
	b.eq	LBB0_90
LBB0_95:                                ;   Parent Loop BB0_87 Depth=1
                                        ;     Parent Loop BB0_89 Depth=2
                                        ;       Parent Loop BB0_91 Depth=3
                                        ; =>      This Inner Loop Header: Depth=4
	cmp	w26, #3
	b.ne	LBB0_99
; %bb.96:                               ;   in Loop: Header=BB0_95 Depth=4
	cmp	w24, #1
	b.hi	LBB0_94
; %bb.97:                               ;   in Loop: Header=BB0_95 Depth=4
	cmp	w28, #10
	b.lo	LBB0_94
; %bb.98:                               ;   in Loop: Header=BB0_95 Depth=4
	sub	w8, w28, #11
	cmp	w8, #3
	b.hs	LBB0_103
	b	LBB0_94
LBB0_99:                                ;   in Loop: Header=BB0_95 Depth=4
	cmp	w28, #8
	b.eq	LBB0_94
; %bb.100:                              ;   in Loop: Header=BB0_95 Depth=4
	cmp	w28, #6
	b.eq	LBB0_94
; %bb.101:                              ;   in Loop: Header=BB0_95 Depth=4
	cmp	w24, #2
	b.lo	LBB0_94
; %bb.102:                              ;   in Loop: Header=BB0_95 Depth=4
	cmp	w28, #13
	b.hi	LBB0_94
LBB0_103:                               ;   in Loop: Header=BB0_95 Depth=4
	ldr	x8, [sp, #304]
	cmp	x20, x8
	b.lo	LBB0_92
; %bb.104:                              ;   in Loop: Header=BB0_95 Depth=4
	ldr	x25, [sp, #288]
	sub	x26, x20, x25
	asr	x9, x26, #3
	mov	x10, #28087                     ; =0x6db7
	movk	x10, #46811, lsl #16
	movk	x10, #56173, lsl #32
	movk	x10, #28086, lsl #48
	mov	x11, #1                         ; =0x1
	madd	x9, x9, x10, x11
	cmp	x9, x23
	b.hi	LBB0_154
; %bb.105:                              ;   in Loop: Header=BB0_95 Depth=4
	sub	x8, x8, x25
	asr	x8, x8, #3
	mul	x8, x8, x10
	lsl	x10, x8, #1
	cmp	x10, x9
	csel	x9, x10, x9, hi
	mov	x10, #37449                     ; =0x9249
	movk	x10, #18724, lsl #16
	movk	x10, #9362, lsl #32
	movk	x10, #585, lsl #48
	cmp	x8, x10
	csel	x20, x9, x23, lo
	cmp	x20, x23
	b.hi	LBB0_153
; %bb.106:                              ;   in Loop: Header=BB0_95 Depth=4
	lsl	x8, x20, #6
	sub	x0, x8, x20, lsl #3
Ltmp32:
	bl	__Znwm
Ltmp33:
; %bb.107:                              ;   in Loop: Header=BB0_95 Depth=4
	mov	x27, x0
	add	x8, x0, x26
	stp	w21, w24, [x8]
	mov	w9, #56                         ; =0x38
	madd	x22, x20, x9, x0
	stp	w19, w28, [x8, #8]
	add	x20, x8, #56
	movi.2d	v0, #0000000000000000
	stp	q0, q0, [x8, #16]
	str	xzr, [x8, #48]
	mov	x1, x25
	mov	x2, x26
	bl	_memcpy
	stp	x27, x20, [sp, #288]
	str	x22, [sp, #304]
	cbz	x25, LBB0_109
; %bb.108:                              ;   in Loop: Header=BB0_95 Depth=4
	mov	x0, x25
	bl	__ZdlPv
LBB0_109:                               ;   in Loop: Header=BB0_95 Depth=4
	ldr	x22, [sp, #240]                 ; 8-byte Folded Reload
	ldr	w26, [sp, #236]                 ; 4-byte Folded Reload
	b	LBB0_93
LBB0_110:                               ;   in Loop: Header=BB0_87 Depth=1
	ldr	x8, [sp, #288]
	ldr	x9, [sp, #208]                  ; 8-byte Folded Reload
	add	x24, x9, x8
	sub	x8, x20, x24
	cmp	x8, #57
	ldr	x27, [sp, #152]                 ; 8-byte Folded Reload
	add	x28, sp, #360
	b.lt	LBB0_86
; %bb.111:                              ;   in Loop: Header=BB0_87 Depth=1
	sub	x25, x20, #56
	cmp	x25, x24
	b.ls	LBB0_86
; %bb.112:                              ;   in Loop: Header=BB0_87 Depth=1
	lsr	x8, x8, #3
	mov	x9, #28087                      ; =0x6db7
	movk	x9, #46811, lsl #16
	movk	x9, #56173, lsl #32
	movk	x9, #28086, lsl #48
	mul	x20, x8, x9
	b	LBB0_114
LBB0_113:                               ;   in Loop: Header=BB0_114 Depth=2
	add	x24, x24, #56
	mov	x20, x19
	cmp	x24, x25
	b.hs	LBB0_86
LBB0_114:                               ;   Parent Loop BB0_87 Depth=1
                                        ; =>  This Loop Header: Depth=2
                                        ;       Child Loop BB0_123 Depth 3
	subs	x19, x20, #1
	b.eq	LBB0_113
; %bb.115:                              ;   in Loop: Header=BB0_114 Depth=2
	cbz	x20, LBB0_120
; %bb.116:                              ;   in Loop: Header=BB0_114 Depth=2
	clz	x8, x20
	lsl	x9, x20, x8
	tst	x9, #0x7fffffffffffffff
	mov	w9, #63                         ; =0x3f
	cinc	x9, x9, ne
	sub	x9, x9, x8
	stp	x28, x9, [x29, #-160]
	add	x8, x9, #31
	lsr	x10, x8, #5
	udiv	w8, w9, w10
	stp	x8, x10, [x29, #-144]
	mov	x11, #-1                        ; =0xffffffffffffffff
	lsl	x11, x11, x8
	and	x11, x11, #0x100000000
	cmp	w8, #64
	csel	x11, x11, xzr, lo
	stur	x11, [x29, #-120]
	eor	x12, x11, #0x100000000
	udiv	x11, x11, x10
	cmp	x12, x11
	b.ls	LBB0_118
; %bb.117:                              ;   in Loop: Header=BB0_114 Depth=2
	add	x10, x10, #1
	udiv	w8, w9, w10
	stp	x8, x10, [x29, #-144]
	mov	x11, #-1                        ; =0xffffffffffffffff
	lsl	x11, x11, x8
	and	x11, x11, #0x100000000
	stur	x11, [x29, #-120]
LBB0_118:                               ;   in Loop: Header=BB0_114 Depth=2
	udiv	w11, w9, w10
	msub	w9, w11, w10, w9
	sub	x9, x10, x9
	stur	x9, [x29, #-128]
	cmp	x8, #63
	b.hs	LBB0_121
; %bb.119:                              ;   in Loop: Header=BB0_114 Depth=2
	add	x9, x8, #1
	mov	w10, #-2147483648               ; =0x80000000
	lsr	x10, x10, x8
	lsl	x9, x10, x9
	stur	x9, [x29, #-112]
	neg	w9, w8
	mov	w10, #-1                        ; =0xffffffff
	lsr	w9, w10, w9
	cmp	x8, #0
	csel	w9, wzr, w9, eq
	stur	w9, [x29, #-104]
	mvn	w9, w8
	lsr	w9, w10, w9
	cmp	x8, #31
	csinv	w8, w9, wzr, lo
	b	LBB0_122
LBB0_120:                               ;   in Loop: Header=BB0_114 Depth=2
	stur	x28, [x29, #-160]
	sub	x8, x29, #160
	ldr	q0, [sp, #192]                  ; 16-byte Folded Reload
	stur	q0, [x8, #8]
	ldr	q0, [sp, #160]                  ; 16-byte Folded Reload
	stur	q0, [x8, #24]
	ldr	q0, [sp, #128]                  ; 16-byte Folded Reload
	stur	q0, [x8, #40]
	movi.2d	v0, #0xffffffffffffffff
	stur	d0, [x29, #-104]
Ltmp43:
	sub	x0, x29, #160
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
Ltmp44:
	b	LBB0_125
LBB0_121:                               ;   in Loop: Header=BB0_114 Depth=2
	stur	xzr, [x29, #-112]
	neg	w9, w8
	mov	w8, #-1                         ; =0xffffffff
	lsr	w9, w8, w9
	stur	w9, [x29, #-104]
LBB0_122:                               ;   in Loop: Header=BB0_114 Depth=2
	stur	w8, [x29, #-100]
LBB0_123:                               ;   Parent Loop BB0_87 Depth=1
                                        ;     Parent Loop BB0_114 Depth=2
                                        ; =>    This Inner Loop Header: Depth=3
Ltmp40:
	sub	x0, x29, #160
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
Ltmp41:
; %bb.124:                              ;   in Loop: Header=BB0_123 Depth=3
	cmp	x0, x20
	b.hs	LBB0_123
LBB0_125:                               ;   in Loop: Header=BB0_114 Depth=2
	cbz	x0, LBB0_113
; %bb.126:                              ;   in Loop: Header=BB0_114 Depth=2
	ldr	x8, [x24, #48]
	ldp	q1, q0, [x24, #16]
	mov	w9, #56                         ; =0x38
	madd	x9, x0, x9, x24
	ldr	q2, [x24]
	ldp	q4, q3, [x9, #16]
	ldr	x10, [x9, #48]
	ldr	q5, [x9]
	str	x10, [x24, #48]
	stp	q4, q3, [x24, #16]
	str	q5, [x24]
	stp	q2, q1, [x9]
	str	q0, [x9, #32]
	str	x8, [x9, #48]
	b	LBB0_113
LBB0_127:
	mov	x27, #0                         ; =0x0
	stp	xzr, xzr, [sp, #288]
	str	xzr, [sp, #304]
LBB0_128:
	ldr	x8, [sp, #2856]
	add	x9, x8, #1
	lsr	x10, x9, #4
	mov	x16, #3361                      ; =0xd21
	movk	x16, #8402, lsl #16
	movk	x16, #53773, lsl #32
	movk	x16, #3360, lsl #48
	umulh	x10, x10, x16
	lsr	x10, x10, #1
	mov	w11, #624                       ; =0x270
	msub	x9, x10, x11, x9
	add	x10, sp, #360
	ldr	w12, [x10, x8, lsl #2]
	and	w12, w12, #0x80000000
	ldr	w13, [x10, x9, lsl #2]
	and	w14, w13, #0x7ffffffe
	orr	w12, w14, w12
	add	x14, x8, #397
	lsr	x15, x14, #4
	umulh	x15, x15, x16
	lsr	x15, x15, #1
	msub	x11, x15, x11, x14
	ldr	w11, [x10, x11, lsl #2]
	tst	w13, #0x1
	mov	w13, #45279                     ; =0xb0df
	movk	w13, #39176, lsl #16
	csel	w13, w13, wzr, ne
	eor	w11, w13, w11
	eor	w11, w11, w12, lsr #1
	str	w11, [x10, x8, lsl #2]
	eor	w8, w11, w11, lsr #11
	str	x9, [sp, #2856]
	mov	w9, #22144                      ; =0x5680
	movk	w9, #40236, lsl #16
	and	w9, w9, w8, lsl #7
	eor	w8, w9, w8
	mov	w9, #-272236544                 ; =0xefc60000
	and	w9, w9, w8, lsl #15
	eor	w8, w9, w8
	eor	w8, w8, w8, lsr #18
	mov	w9, #43691                      ; =0xaaab
	movk	w9, #43690, lsl #16
	umull	x9, w8, w9
	lsr	x9, x9, #37
	mov	w10, #48                        ; =0x30
	msub	w8, w9, w10, w8
	lsl	w8, w8, #4
Lloh22:
	adrp	x9, __ZL4page@PAGE
Lloh23:
	add	x9, x9, __ZL4page@PAGEOFF
	add	x8, x9, w8, uxtw #3
	str	x8, [sp, #280]
	add	x8, x8, #2048
	str	x8, [sp, #272]
Ltmp46:
	mov	w0, #8                          ; =0x8
	bl	__Znwm
Ltmp47:
; %bb.129:
Ltmp49:
	mov	x22, x0
	bl	__ZNSt3__115__thread_structC1Ev
Ltmp50:
; %bb.130:
	stur	x22, [x29, #-160]
Ltmp52:
	mov	w0, #40                         ; =0x28
	bl	__Znwm
Ltmp53:
; %bb.131:
	mov	x3, x0
	stp	x0, xzr, [x29, #-168]
	add	x8, sp, #288
	stp	x22, x8, [x0]
	add	x8, sp, #280
	add	x9, sp, #272
	stp	x8, x9, [x0, #16]
	add	x8, sp, #336
	str	x8, [x0, #32]
Ltmp55:
Lloh24:
	adrp	x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_0EEEEEPvS9_@PAGE
Lloh25:
	add	x2, x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_0EEEEEPvS9_@PAGEOFF
	add	x0, sp, #264
	mov	x1, #0                          ; =0x0
	bl	_pthread_create
Ltmp56:
; %bb.132:
	cbnz	w0, LBB0_158
; %bb.133:
	ldp	x22, x19, [sp, #288]
	cmp	x22, x19
	b.eq	LBB0_137
; %bb.134:
	mov	x23, #0                         ; =0x0
	mov	w20, #10                        ; =0xa
	mov	w21, #144                       ; =0x90
	mov	w24, #24                        ; =0x18
	mov	w25, #384                       ; =0x180
Lloh26:
	adrp	x26, __ZL5calls@PAGE
Lloh27:
	add	x26, x26, __ZL5calls@PAGEOFF
LBB0_135:                               ; =>This Inner Loop Header: Depth=1
	ldp	w9, w8, [x22, #8]
                                        ; kill: def $w9 killed $w9 def $x9
	sxtw	x9, w9
	cmp	w8, #12
	csel	w8, w20, w8, gt
	ldr	x8, [x26, w8, sxtw #3]
	ldp	x1, x0, [sp, #272]
	ldr	x10, [sp, #312]
	ldpsw	x11, x12, [x22]
	smaddl	x10, w11, w21, x10
	smull	x13, w12, w24
	ldr	x2, [x10, x13]
	smaddl	x10, w11, w25, x27
	add	x10, x10, x12, lsl #6
	add	x9, x10, x9, lsl #4
	ldp	x4, x5, [x9]
Ltmp60:
	mov	x3, x23
	mov	x6, x22
	blr	x8
Ltmp61:
; %bb.136:                              ;   in Loop: Header=BB0_135 Depth=1
	add	x23, x23, #1792
	add	x22, x22, #56
	cmp	x22, x19
	b.ne	LBB0_135
LBB0_137:
Ltmp63:
	add	x0, sp, #264
	bl	__ZNSt3__16thread4joinEv
Ltmp64:
; %bb.138:
Lloh28:
	adrp	x0, l_.str.30@PAGE
Lloh29:
	add	x0, x0, l_.str.30@PAGEOFF
	bl	_puts
	ldp	x19, x20, [sp, #288]
	cmp	x19, x20
	ldr	x26, [sp, #112]                 ; 8-byte Folded Reload
	b.eq	LBB0_141
; %bb.139:
Lloh30:
	adrp	x21, _pname@PAGE
Lloh31:
	add	x21, x21, _pname@PAGEOFF
Lloh32:
	adrp	x23, __ZL4lens@PAGE
Lloh33:
	add	x23, x23, __ZL4lens@PAGEOFF
Lloh34:
	adrp	x24, _cname@PAGE
Lloh35:
	add	x24, x24, _cname@PAGEOFF
	mov	w25, #-1                        ; =0xffffffff
Lloh36:
	adrp	x22, l_.str.31@PAGE
Lloh37:
	add	x22, x22, l_.str.31@PAGEOFF
LBB0_140:                               ; =>This Inner Loop Header: Depth=1
	ldp	w9, w8, [x19]
                                        ; kill: def $w8 killed $w8 def $x8
	sxtw	x8, w8
	ldr	x8, [x21, x8, lsl #3]
	ldpsw	x10, x11, [x19, #8]
	ldr	x11, [x24, x11, lsl #3]
	ldr	q0, [x19, #16]
	ldr	d1, [x19, #32]
	ldp	w12, w13, [x19, #40]
	ldp	w14, w15, [x19, #48]
	stp	x14, x15, [sp, #88]
	stp	x12, x13, [sp, #72]
	str	d1, [sp, #64]
	str	q0, [sp, #48]
	ldr	w10, [x23, x10, lsl #2]
	stp	x25, x11, [sp, #32]
	stp	x8, x10, [sp, #16]
	stp	x26, x9, [sp]
	mov	x0, x22
	bl	_printf
	add	x19, x19, #56
	cmp	x19, x20
	b.ne	LBB0_140
LBB0_141:
	add	x0, sp, #264
	bl	__ZNSt3__16threadD1Ev
	ldr	x0, [sp, #288]
	cbz	x0, LBB0_143
; %bb.142:
	str	x0, [sp, #296]
	bl	__ZdlPv
LBB0_143:
	ldr	x20, [sp, #240]                 ; 8-byte Folded Reload
	cbz	x27, LBB0_145
; %bb.144:
	mov	x0, x27
	bl	__ZdlPv
LBB0_145:
	ldr	x19, [sp, #312]
	cbz	x19, LBB0_150
; %bb.146:
	ldr	x21, [sp, #320]
	mov	x0, x19
	cmp	x19, x21
	b.eq	LBB0_149
LBB0_147:                               ; =>This Inner Loop Header: Depth=1
	sub	x21, x21, #144
	mov	x0, x21
	bl	__ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_
	cmp	x21, x19
	b.ne	LBB0_147
; %bb.148:
	ldr	x0, [sp, #312]
LBB0_149:
	str	x19, [sp, #320]
	bl	__ZdlPv
LBB0_150:
	mov	x0, x20
	bl	__ZdlPv
	ldr	x0, [sp, #184]                  ; 8-byte Folded Reload
	bl	__ZdlPv
	ldr	x0, [sp, #336]
	cbz	x0, LBB0_152
; %bb.151:
	str	x0, [sp, #344]
	bl	__ZdlPv
LBB0_152:
	mov	w0, #0                          ; =0x0
	add	sp, sp, #3008
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #48]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #32]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #16]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp], #96             ; 16-byte Folded Reload
	ret
LBB0_153:
Ltmp35:
	bl	__ZSt28__throw_bad_array_new_lengthB9nqe210106v
Ltmp36:
	b	LBB0_159
LBB0_154:
Ltmp37:
	bl	__ZNSt3__16vectorI3JobNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
Ltmp38:
	b	LBB0_159
LBB0_155:
Ltmp29:
	bl	__ZNSt3__16vectorI7TrafficNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
Ltmp30:
	b	LBB0_159
LBB0_156:
Ltmp27:
	bl	__ZSt28__throw_bad_array_new_lengthB9nqe210106v
Ltmp28:
	b	LBB0_159
LBB0_157:
	bl	_main.cold.1
LBB0_158:
Ltmp57:
Lloh38:
	adrp	x1, l_.str.34@PAGE
Lloh39:
	add	x1, x1, l_.str.34@PAGEOFF
	bl	__ZNSt3__120__throw_system_errorEiPKc
Ltmp58:
LBB0_159:
	brk	#0x1
LBB0_160:
	bl	_main.cold.3
LBB0_161:
Ltmp23:
	mov	x21, x0
	ldr	x19, [sp, #312]
	cbnz	x19, LBB0_190
	b	LBB0_194
LBB0_162:
Ltmp20:
	mov	x21, x0
	sub	x0, x29, #160
	bl	__ZNSt3__128__exception_guard_exceptionsINS_6vectorINS_5arrayINS1_I7TrafficNS_9allocatorIS3_EEEELm6EEENS4_IS7_EEE16__destroy_vectorEED1B9nqe210106Ev
	b	LBB0_194
LBB0_163:
Ltmp65:
	b	LBB0_174
LBB0_164:
Ltmp54:
	mov	x21, x0
	b	LBB0_170
LBB0_165:
Ltmp51:
	mov	x21, x0
	mov	x0, x22
	bl	__ZdlPv
	b	LBB0_175
LBB0_166:
Ltmp48:
	mov	x21, x0
	b	LBB0_175
LBB0_167:
Ltmp5:
	mov	x21, x0
	b	LBB0_195
LBB0_168:
Ltmp2:
	mov	x21, x0
	b	LBB0_196
LBB0_169:
Ltmp59:
	mov	x21, x0
	sub	x0, x29, #168
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_0EEENS3_IS7_EEED1B9nqe210106Ev
LBB0_170:
	sub	x0, x29, #160
	bl	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	b	LBB0_175
LBB0_171:
Ltmp17:
	mov	x21, x0
	b	LBB0_194
LBB0_172:
Ltmp11:
	mov	x21, x0
	b	LBB0_194
LBB0_173:
Ltmp62:
LBB0_174:
	mov	x21, x0
	add	x0, sp, #264
	bl	__ZNSt3__16threadD1Ev
LBB0_175:
	ldr	x22, [sp, #240]                 ; 8-byte Folded Reload
	b	LBB0_185
LBB0_176:
Ltmp45:
	mov	x21, x0
	b	LBB0_185
LBB0_177:
Ltmp14:
	mov	x21, x0
	b	LBB0_194
LBB0_178:
Ltmp8:
	mov	x21, x0
	b	LBB0_194
LBB0_179:
Ltmp42:
	mov	x21, x0
	b	LBB0_185
LBB0_180:
Ltmp26:
	mov	x21, x0
	ldr	x27, [sp, #152]                 ; 8-byte Folded Reload
	mov	x22, x20
	b	LBB0_189
LBB0_181:
Ltmp31:
	mov	x21, x0
	ldr	x27, [sp, #152]                 ; 8-byte Folded Reload
	b	LBB0_189
LBB0_182:
Ltmp34:
	b	LBB0_184
LBB0_183:
Ltmp39:
LBB0_184:
	mov	x21, x0
	ldr	x27, [sp, #152]                 ; 8-byte Folded Reload
LBB0_185:
	ldr	x0, [sp, #288]
	cbnz	x0, LBB0_188
; %bb.186:
	cbnz	x27, LBB0_189
LBB0_187:
	ldr	x19, [sp, #312]
	cbnz	x19, LBB0_190
	b	LBB0_194
LBB0_188:
	str	x0, [sp, #296]
	bl	__ZdlPv
	cbz	x27, LBB0_187
LBB0_189:
	mov	x0, x27
	bl	__ZdlPv
	ldr	x19, [sp, #312]
	cbz	x19, LBB0_194
LBB0_190:
	ldr	x22, [sp, #320]
	mov	x0, x19
	cmp	x19, x22
	b.eq	LBB0_193
LBB0_191:                               ; =>This Inner Loop Header: Depth=1
	sub	x22, x22, #144
	mov	x0, x22
	bl	__ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_
	cmp	x22, x19
	b.ne	LBB0_191
; %bb.192:
	ldr	x0, [sp, #312]
LBB0_193:
	str	x19, [sp, #320]
	bl	__ZdlPv
	ldr	x22, [sp, #240]                 ; 8-byte Folded Reload
LBB0_194:
	mov	x0, x22
	bl	__ZdlPv
LBB0_195:
	ldr	x0, [sp, #184]                  ; 8-byte Folded Reload
	bl	__ZdlPv
LBB0_196:
	ldr	x0, [sp, #336]
	cbz	x0, LBB0_198
; %bb.197:
	str	x0, [sp, #344]
	bl	__ZdlPv
LBB0_198:
	mov	x0, x21
	bl	__Unwind_Resume
	.loh AdrpLdr	Lloh4, Lloh5
	.loh AdrpAdd	Lloh2, Lloh3
	.loh AdrpAdrp	Lloh0, Lloh2
	.loh AdrpLdr	Lloh0, Lloh1
	.loh AdrpLdr	Lloh6, Lloh7
	.loh AdrpLdr	Lloh10, Lloh11
	.loh AdrpLdr	Lloh8, Lloh9
	.loh AdrpLdr	Lloh12, Lloh13
	.loh AdrpLdr	Lloh16, Lloh17
	.loh AdrpLdr	Lloh14, Lloh15
	.loh AdrpLdr	Lloh20, Lloh21
	.loh AdrpLdr	Lloh18, Lloh19
	.loh AdrpAdd	Lloh22, Lloh23
	.loh AdrpAdd	Lloh24, Lloh25
	.loh AdrpAdd	Lloh26, Lloh27
	.loh AdrpAdd	Lloh28, Lloh29
	.loh AdrpAdd	Lloh36, Lloh37
	.loh AdrpAdd	Lloh34, Lloh35
	.loh AdrpAdd	Lloh32, Lloh33
	.loh AdrpAdd	Lloh30, Lloh31
	.loh AdrpAdd	Lloh38, Lloh39
Lfunc_end0:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table0:
Lexception0:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end0-Lcst_begin0
Lcst_begin0:
	.uleb128 Lfunc_begin0-Lfunc_begin0      ; >> Call Site 1 <<
	.uleb128 Ltmp0-Lfunc_begin0             ;   Call between Lfunc_begin0 and Ltmp0
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp0-Lfunc_begin0             ; >> Call Site 2 <<
	.uleb128 Ltmp1-Ltmp0                    ;   Call between Ltmp0 and Ltmp1
	.uleb128 Ltmp2-Lfunc_begin0             ;     jumps to Ltmp2
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp1-Lfunc_begin0             ; >> Call Site 3 <<
	.uleb128 Ltmp3-Ltmp1                    ;   Call between Ltmp1 and Ltmp3
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp3-Lfunc_begin0             ; >> Call Site 4 <<
	.uleb128 Ltmp4-Ltmp3                    ;   Call between Ltmp3 and Ltmp4
	.uleb128 Ltmp5-Lfunc_begin0             ;     jumps to Ltmp5
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp4-Lfunc_begin0             ; >> Call Site 5 <<
	.uleb128 Ltmp9-Ltmp4                    ;   Call between Ltmp4 and Ltmp9
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp9-Lfunc_begin0             ; >> Call Site 6 <<
	.uleb128 Ltmp10-Ltmp9                   ;   Call between Ltmp9 and Ltmp10
	.uleb128 Ltmp11-Lfunc_begin0            ;     jumps to Ltmp11
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp6-Lfunc_begin0             ; >> Call Site 7 <<
	.uleb128 Ltmp7-Ltmp6                    ;   Call between Ltmp6 and Ltmp7
	.uleb128 Ltmp8-Lfunc_begin0             ;     jumps to Ltmp8
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp15-Lfunc_begin0            ; >> Call Site 8 <<
	.uleb128 Ltmp16-Ltmp15                  ;   Call between Ltmp15 and Ltmp16
	.uleb128 Ltmp17-Lfunc_begin0            ;     jumps to Ltmp17
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp12-Lfunc_begin0            ; >> Call Site 9 <<
	.uleb128 Ltmp13-Ltmp12                  ;   Call between Ltmp12 and Ltmp13
	.uleb128 Ltmp14-Lfunc_begin0            ;     jumps to Ltmp14
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp18-Lfunc_begin0            ; >> Call Site 10 <<
	.uleb128 Ltmp19-Ltmp18                  ;   Call between Ltmp18 and Ltmp19
	.uleb128 Ltmp20-Lfunc_begin0            ;     jumps to Ltmp20
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp19-Lfunc_begin0            ; >> Call Site 11 <<
	.uleb128 Ltmp21-Ltmp19                  ;   Call between Ltmp19 and Ltmp21
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp21-Lfunc_begin0            ; >> Call Site 12 <<
	.uleb128 Ltmp22-Ltmp21                  ;   Call between Ltmp21 and Ltmp22
	.uleb128 Ltmp23-Lfunc_begin0            ;     jumps to Ltmp23
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp22-Lfunc_begin0            ; >> Call Site 13 <<
	.uleb128 Ltmp24-Ltmp22                  ;   Call between Ltmp22 and Ltmp24
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp24-Lfunc_begin0            ; >> Call Site 14 <<
	.uleb128 Ltmp25-Ltmp24                  ;   Call between Ltmp24 and Ltmp25
	.uleb128 Ltmp26-Lfunc_begin0            ;     jumps to Ltmp26
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp25-Lfunc_begin0            ; >> Call Site 15 <<
	.uleb128 Ltmp32-Ltmp25                  ;   Call between Ltmp25 and Ltmp32
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp32-Lfunc_begin0            ; >> Call Site 16 <<
	.uleb128 Ltmp33-Ltmp32                  ;   Call between Ltmp32 and Ltmp33
	.uleb128 Ltmp34-Lfunc_begin0            ;     jumps to Ltmp34
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp33-Lfunc_begin0            ; >> Call Site 17 <<
	.uleb128 Ltmp43-Ltmp33                  ;   Call between Ltmp33 and Ltmp43
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp43-Lfunc_begin0            ; >> Call Site 18 <<
	.uleb128 Ltmp44-Ltmp43                  ;   Call between Ltmp43 and Ltmp44
	.uleb128 Ltmp45-Lfunc_begin0            ;     jumps to Ltmp45
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp40-Lfunc_begin0            ; >> Call Site 19 <<
	.uleb128 Ltmp41-Ltmp40                  ;   Call between Ltmp40 and Ltmp41
	.uleb128 Ltmp42-Lfunc_begin0            ;     jumps to Ltmp42
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp46-Lfunc_begin0            ; >> Call Site 20 <<
	.uleb128 Ltmp47-Ltmp46                  ;   Call between Ltmp46 and Ltmp47
	.uleb128 Ltmp48-Lfunc_begin0            ;     jumps to Ltmp48
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp49-Lfunc_begin0            ; >> Call Site 21 <<
	.uleb128 Ltmp50-Ltmp49                  ;   Call between Ltmp49 and Ltmp50
	.uleb128 Ltmp51-Lfunc_begin0            ;     jumps to Ltmp51
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp52-Lfunc_begin0            ; >> Call Site 22 <<
	.uleb128 Ltmp53-Ltmp52                  ;   Call between Ltmp52 and Ltmp53
	.uleb128 Ltmp54-Lfunc_begin0            ;     jumps to Ltmp54
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp55-Lfunc_begin0            ; >> Call Site 23 <<
	.uleb128 Ltmp56-Ltmp55                  ;   Call between Ltmp55 and Ltmp56
	.uleb128 Ltmp59-Lfunc_begin0            ;     jumps to Ltmp59
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp60-Lfunc_begin0            ; >> Call Site 24 <<
	.uleb128 Ltmp61-Ltmp60                  ;   Call between Ltmp60 and Ltmp61
	.uleb128 Ltmp62-Lfunc_begin0            ;     jumps to Ltmp62
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp63-Lfunc_begin0            ; >> Call Site 25 <<
	.uleb128 Ltmp64-Ltmp63                  ;   Call between Ltmp63 and Ltmp64
	.uleb128 Ltmp65-Lfunc_begin0            ;     jumps to Ltmp65
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp35-Lfunc_begin0            ; >> Call Site 26 <<
	.uleb128 Ltmp38-Ltmp35                  ;   Call between Ltmp35 and Ltmp38
	.uleb128 Ltmp39-Lfunc_begin0            ;     jumps to Ltmp39
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp29-Lfunc_begin0            ; >> Call Site 27 <<
	.uleb128 Ltmp28-Ltmp29                  ;   Call between Ltmp29 and Ltmp28
	.uleb128 Ltmp31-Lfunc_begin0            ;     jumps to Ltmp31
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp28-Lfunc_begin0            ; >> Call Site 28 <<
	.uleb128 Ltmp57-Ltmp28                  ;   Call between Ltmp28 and Ltmp57
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp57-Lfunc_begin0            ; >> Call Site 29 <<
	.uleb128 Ltmp58-Ltmp57                  ;   Call between Ltmp57 and Ltmp58
	.uleb128 Ltmp59-Lfunc_begin0            ;     jumps to Ltmp59
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp58-Lfunc_begin0            ; >> Call Site 30 <<
	.uleb128 Lfunc_end0-Ltmp58              ;   Call between Ltmp58 and Lfunc_end0
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
Lcst_end0:
	.p2align	2, 0x0
                                        ; -- End function
	.section	__TEXT,__text,regular,pure_instructions
	.private_extern	__ZNSt3__120__throw_length_errorB9nqe210106EPKc ; -- Begin function _ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.globl	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.weak_def_can_be_hidden	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.p2align	2
__ZNSt3__120__throw_length_errorB9nqe210106EPKc: ; @_ZNSt3__120__throw_length_errorB9nqe210106EPKc
Lfunc_begin1:
	.cfi_startproc
	.cfi_personality 155, ___gxx_personality_v0
	.cfi_lsda 16, Lexception1
; %bb.0:
	stp	x20, x19, [sp, #-32]!           ; 16-byte Folded Spill
	stp	x29, x30, [sp, #16]             ; 16-byte Folded Spill
	add	x29, sp, #16
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	mov	x20, x0
	mov	w0, #16                         ; =0x10
	bl	___cxa_allocate_exception
	mov	x19, x0
Ltmp66:
	mov	x1, x20
	bl	__ZNSt12length_errorC1B9nqe210106EPKc
Ltmp67:
; %bb.1:
Lloh40:
	adrp	x1, __ZTISt12length_error@GOTPAGE
Lloh41:
	ldr	x1, [x1, __ZTISt12length_error@GOTPAGEOFF]
Lloh42:
	adrp	x2, __ZNSt12length_errorD1Ev@GOTPAGE
Lloh43:
	ldr	x2, [x2, __ZNSt12length_errorD1Ev@GOTPAGEOFF]
	mov	x0, x19
	bl	___cxa_throw
LBB1_2:
Ltmp68:
	mov	x20, x0
	mov	x0, x19
	bl	___cxa_free_exception
	mov	x0, x20
	bl	__Unwind_Resume
	.loh AdrpLdrGot	Lloh42, Lloh43
	.loh AdrpLdrGot	Lloh40, Lloh41
Lfunc_end1:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table1:
Lexception1:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end1-Lcst_begin1
Lcst_begin1:
	.uleb128 Lfunc_begin1-Lfunc_begin1      ; >> Call Site 1 <<
	.uleb128 Ltmp66-Lfunc_begin1            ;   Call between Lfunc_begin1 and Ltmp66
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp66-Lfunc_begin1            ; >> Call Site 2 <<
	.uleb128 Ltmp67-Ltmp66                  ;   Call between Ltmp66 and Ltmp67
	.uleb128 Ltmp68-Lfunc_begin1            ;     jumps to Ltmp68
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp67-Lfunc_begin1            ; >> Call Site 3 <<
	.uleb128 Lfunc_end1-Ltmp67              ;   Call between Ltmp67 and Lfunc_end1
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
Lcst_end1:
	.p2align	2, 0x0
                                        ; -- End function
	.section	__TEXT,__text,regular,pure_instructions
	.private_extern	__ZNSt12length_errorC1B9nqe210106EPKc ; -- Begin function _ZNSt12length_errorC1B9nqe210106EPKc
	.globl	__ZNSt12length_errorC1B9nqe210106EPKc
	.weak_def_can_be_hidden	__ZNSt12length_errorC1B9nqe210106EPKc
	.p2align	2
__ZNSt12length_errorC1B9nqe210106EPKc:  ; @_ZNSt12length_errorC1B9nqe210106EPKc
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	bl	__ZNSt11logic_errorC2EPKc
Lloh44:
	adrp	x8, __ZTVSt12length_error@GOTPAGE
Lloh45:
	ldr	x8, [x8, __ZTVSt12length_error@GOTPAGEOFF]
	add	x8, x8, #16
	str	x8, [x0]
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
	.loh AdrpLdrGot	Lloh44, Lloh45
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZSt28__throw_bad_array_new_lengthB9nqe210106v ; -- Begin function _ZSt28__throw_bad_array_new_lengthB9nqe210106v
	.globl	__ZSt28__throw_bad_array_new_lengthB9nqe210106v
	.weak_def_can_be_hidden	__ZSt28__throw_bad_array_new_lengthB9nqe210106v
	.p2align	2
__ZSt28__throw_bad_array_new_lengthB9nqe210106v: ; @_ZSt28__throw_bad_array_new_lengthB9nqe210106v
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	mov	w0, #8                          ; =0x8
	bl	___cxa_allocate_exception
	bl	__ZNSt20bad_array_new_lengthC1Ev
Lloh46:
	adrp	x1, __ZTISt20bad_array_new_length@GOTPAGE
Lloh47:
	ldr	x1, [x1, __ZTISt20bad_array_new_length@GOTPAGEOFF]
Lloh48:
	adrp	x2, __ZNSt20bad_array_new_lengthD1Ev@GOTPAGE
Lloh49:
	ldr	x2, [x2, __ZNSt20bad_array_new_lengthD1Ev@GOTPAGEOFF]
	bl	___cxa_throw
	.loh AdrpLdrGot	Lloh48, Lloh49
	.loh AdrpLdrGot	Lloh46, Lloh47
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__128__exception_guard_exceptionsINS_6vectorINS_5arrayINS1_I7TrafficNS_9allocatorIS3_EEEELm6EEENS4_IS7_EEE16__destroy_vectorEED1B9nqe210106Ev ; -- Begin function _ZNSt3__128__exception_guard_exceptionsINS_6vectorINS_5arrayINS1_I7TrafficNS_9allocatorIS3_EEEELm6EEENS4_IS7_EEE16__destroy_vectorEED1B9nqe210106Ev
	.globl	__ZNSt3__128__exception_guard_exceptionsINS_6vectorINS_5arrayINS1_I7TrafficNS_9allocatorIS3_EEEELm6EEENS4_IS7_EEE16__destroy_vectorEED1B9nqe210106Ev
	.weak_def_can_be_hidden	__ZNSt3__128__exception_guard_exceptionsINS_6vectorINS_5arrayINS1_I7TrafficNS_9allocatorIS3_EEEELm6EEENS4_IS7_EEE16__destroy_vectorEED1B9nqe210106Ev
	.p2align	2
__ZNSt3__128__exception_guard_exceptionsINS_6vectorINS_5arrayINS1_I7TrafficNS_9allocatorIS3_EEEELm6EEENS4_IS7_EEE16__destroy_vectorEED1B9nqe210106Ev: ; @_ZNSt3__128__exception_guard_exceptionsINS_6vectorINS_5arrayINS1_I7TrafficNS_9allocatorIS3_EEEELm6EEENS4_IS7_EEE16__destroy_vectorEED1B9nqe210106Ev
	.cfi_startproc
; %bb.0:
	ldrb	w8, [x0, #8]
	tbnz	w8, #0, LBB4_7
; %bb.1:
	stp	x22, x21, [sp, #-48]!           ; 16-byte Folded Spill
	stp	x20, x19, [sp, #16]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #32]             ; 16-byte Folded Spill
	add	x29, sp, #32
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	ldr	x20, [x0]
	ldr	x22, [x20]
	cbz	x22, LBB4_6
; %bb.2:
	mov	x21, x0
	ldr	x19, [x20, #8]
	mov	x0, x22
	cmp	x22, x19
	b.eq	LBB4_5
LBB4_3:                                 ; =>This Inner Loop Header: Depth=1
	sub	x19, x19, #144
	mov	x0, x19
	bl	__ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_
	cmp	x19, x22
	b.ne	LBB4_3
; %bb.4:
	ldr	x8, [x21]
	ldr	x0, [x8]
LBB4_5:
	str	x22, [x20, #8]
	bl	__ZdlPv
	mov	x0, x21
LBB4_6:
	ldp	x29, x30, [sp, #32]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #16]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp], #48             ; 16-byte Folded Reload
LBB4_7:
	ret
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_ ; -- Begin function _ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_
	.globl	__ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_
	.weak_def_can_be_hidden	__ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_
	.p2align	2
__ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_: ; @_ZNSt3__112__destroy_atB9nqe210106INS_5arrayINS_6vectorI7TrafficNS_9allocatorIS3_EEEELm6EEELi0EEEvPT_
	.cfi_startproc
; %bb.0:
	stp	x20, x19, [sp, #-32]!           ; 16-byte Folded Spill
	stp	x29, x30, [sp, #16]             ; 16-byte Folded Spill
	add	x29, sp, #16
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	mov	x19, x0
	ldr	x0, [x0, #120]
	cbz	x0, LBB5_2
; %bb.1:
	str	x0, [x19, #128]
	bl	__ZdlPv
LBB5_2:
	ldr	x0, [x19, #96]
	cbz	x0, LBB5_4
; %bb.3:
	str	x0, [x19, #104]
	bl	__ZdlPv
LBB5_4:
	ldr	x0, [x19, #72]
	cbz	x0, LBB5_6
; %bb.5:
	str	x0, [x19, #80]
	bl	__ZdlPv
LBB5_6:
	ldr	x0, [x19, #48]
	cbz	x0, LBB5_8
; %bb.7:
	str	x0, [x19, #56]
	bl	__ZdlPv
LBB5_8:
	ldr	x0, [x19, #24]
	cbz	x0, LBB5_10
; %bb.9:
	str	x0, [x19, #32]
	bl	__ZdlPv
LBB5_10:
	ldr	x0, [x19]
	cbz	x0, LBB5_12
; %bb.11:
	str	x0, [x19, #8]
	ldp	x29, x30, [sp, #16]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp], #32             ; 16-byte Folded Reload
	b	__ZdlPv
LBB5_12:
	ldp	x29, x30, [sp, #16]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp], #32             ; 16-byte Folded Reload
	ret
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__16vectorI7TrafficNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev ; -- Begin function _ZNSt3__16vectorI7TrafficNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.globl	__ZNSt3__16vectorI7TrafficNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.weak_def_can_be_hidden	__ZNSt3__16vectorI7TrafficNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.p2align	2
__ZNSt3__16vectorI7TrafficNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev: ; @_ZNSt3__16vectorI7TrafficNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
Lloh50:
	adrp	x0, l_.str.32@PAGE
Lloh51:
	add	x0, x0, l_.str.32@PAGEOFF
	bl	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.loh AdrpAdd	Lloh50, Lloh51
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__16vectorI3JobNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev ; -- Begin function _ZNSt3__16vectorI3JobNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.globl	__ZNSt3__16vectorI3JobNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.weak_def_can_be_hidden	__ZNSt3__16vectorI3JobNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.p2align	2
__ZNSt3__16vectorI3JobNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev: ; @_ZNSt3__16vectorI3JobNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
Lloh52:
	adrp	x0, l_.str.32@PAGE
Lloh53:
	add	x0, x0, l_.str.32@PAGEOFF
	bl	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.loh AdrpAdd	Lloh52, Lloh53
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #112
	stp	x28, x27, [sp, #16]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #32]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #48]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #64]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #80]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #96]             ; 16-byte Folded Spill
	add	x29, sp, #96
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	mov	x20, x6
	str	x5, [sp, #8]                    ; 8-byte Folded Spill
	mov	x21, x4
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x6, #48]
	mov	w19, #12                        ; =0xc
LBB8_1:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB8_4 Depth 2
	cmp	x28, #256
	b.ne	LBB8_3
; %bb.2:                                ;   in Loop: Header=BB8_1 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
LBB8_3:                                 ;   in Loop: Header=BB8_1 Depth=1
	madd	x8, x28, x19, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w27
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x8, x8, x22, lsl #33
	orr	x8, x8, #0x100000000
	stlr	x8, [x25]
	add	x9, x9, #2
LBB8_4:                                 ;   Parent Loop BB8_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x24]
	cmp	x9, x8, lsr #32
	b.ne	LBB8_4
; %bb.5:                                ;   in Loop: Header=BB8_1 Depth=1
	add	x26, x26, w8, uxtw
	add	w27, w8, #41
	add	x28, x28, #1
	add	x22, x22, #1
	cmp	x28, #1792
	b.ne	LBB8_1
; %bb.6:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	str	d0, [x20, #16]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x20, #52]
	stp	xzr, xzr, [x20, #24]
	cmp	x26, x21
	b.ne	LBB8_9
; %bb.7:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w27, w8
	b.ne	LBB8_9
; %bb.8:
	ldp	x29, x30, [sp, #96]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #80]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #64]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #48]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #32]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #16]             ; 16-byte Folded Reload
	add	sp, sp, #112
	ret
LBB8_9:
Lloh54:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh55:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh56:
	adrp	x1, l_.str.26@PAGE
Lloh57:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh58:
	adrp	x3, l_.str.33@PAGE
Lloh59:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh58, Lloh59
	.loh AdrpAdd	Lloh56, Lloh57
	.loh AdrpAdd	Lloh54, Lloh55
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi1EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi1EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi1EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi1EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi1EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #112
	stp	x28, x27, [sp, #16]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #32]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #48]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #64]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #80]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #96]             ; 16-byte Folded Spill
	add	x29, sp, #96
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	mov	x20, x6
	str	x5, [sp, #8]                    ; 8-byte Folded Spill
	mov	x21, x4
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x6, #48]
	mov	w19, #12                        ; =0xc
	b	LBB9_2
LBB9_1:                                 ;   in Loop: Header=BB9_2 Depth=1
	add	x26, x26, w8, uxtw
	add	w28, w8, #41
	add	x27, x27, #1
	add	x22, x22, #1
	cmp	x27, #1792
	b.eq	LBB9_6
LBB9_2:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB9_5 Depth 2
	cmp	x27, #256
	b.ne	LBB9_4
; %bb.3:                                ;   in Loop: Header=BB9_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
LBB9_4:                                 ;   in Loop: Header=BB9_2 Depth=1
	madd	x8, x27, x19, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w28
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x8, x8, x22, lsl #33
	orr	x8, x8, #0x100000000
	stlr	x8, [x25]
	add	x9, x9, #2
	ldapr	x8, [x24]
	cmp	x9, x8, lsr #32
	b.eq	LBB9_1
LBB9_5:                                 ;   Parent Loop BB9_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	; InlineAsm Start
	yield
	; InlineAsm End
	ldapr	x8, [x24]
	cmp	x9, x8, lsr #32
	b.ne	LBB9_5
	b	LBB9_1
LBB9_6:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	str	d0, [x20, #16]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x20, #52]
	stp	xzr, xzr, [x20, #24]
	cmp	x26, x21
	b.ne	LBB9_9
; %bb.7:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w28, w8
	b.ne	LBB9_9
; %bb.8:
	ldp	x29, x30, [sp, #96]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #80]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #64]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #48]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #32]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #16]             ; 16-byte Folded Reload
	add	sp, sp, #112
	ret
LBB9_9:
Lloh60:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh61:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh62:
	adrp	x1, l_.str.26@PAGE
Lloh63:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh64:
	adrp	x3, l_.str.33@PAGE
Lloh65:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh64, Lloh65
	.loh AdrpAdd	Lloh62, Lloh63
	.loh AdrpAdd	Lloh60, Lloh61
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi2EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi2EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi2EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi2EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi2EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #112
	stp	x28, x27, [sp, #16]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #32]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #48]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #64]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #80]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #96]             ; 16-byte Folded Spill
	add	x29, sp, #96
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	mov	x20, x6
	stp	x5, x4, [sp]                    ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x27, #0                         ; =0x0
	mov	w21, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x6, #48]
	mov	w28, #12                        ; =0xc
	mov	w19, #32                        ; =0x20
	b	LBB10_2
LBB10_1:                                ;   in Loop: Header=BB10_2 Depth=1
	add	x26, x26, w9, uxtw
	add	w21, w9, #41
	add	x27, x27, #1
	add	x22, x22, #1
	cmp	x27, #1792
	b.eq	LBB10_7
LBB10_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB10_6 Depth 2
	cmp	x27, #256
	b.ne	LBB10_4
; %bb.3:                                ;   in Loop: Header=BB10_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
LBB10_4:                                ;   in Loop: Header=BB10_2 Depth=1
	madd	x8, x27, x28, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w21
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x8, x8, x22, lsl #33
	orr	x8, x8, #0x100000000
	stlr	x8, [x25]
	add	x8, x9, #2
	ldapr	x9, [x24]
	cmp	x8, x9, lsr #32
	b.eq	LBB10_1
; %bb.5:                                ;   in Loop: Header=BB10_2 Depth=1
	mov	w10, #1                         ; =0x1
LBB10_6:                                ;   Parent Loop BB10_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	lsl	w9, w10, #1
	cmp	w9, #32
	csel	w11, w9, w19, lt
	; InlineAsm Start
Ltmp77:
	subs	w10, w10, #1
	b.ne	Ltmp77
	; InlineAsm End
	ldapr	x9, [x24]
	cmp	x8, x9, lsr #32
	mov	x10, x11
	b.ne	LBB10_6
	b	LBB10_1
LBB10_7:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	str	d0, [x20, #16]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x20, #52]
	stp	xzr, xzr, [x20, #24]
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB10_10
; %bb.8:
	ldr	x8, [sp]                        ; 8-byte Folded Reload
	cmp	w21, w8
	b.ne	LBB10_10
; %bb.9:
	ldp	x29, x30, [sp, #96]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #80]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #64]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #48]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #32]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #16]             ; 16-byte Folded Reload
	add	sp, sp, #112
	ret
LBB10_10:
Lloh66:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh67:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh68:
	adrp	x1, l_.str.26@PAGE
Lloh69:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh70:
	adrp	x3, l_.str.33@PAGE
Lloh71:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh70, Lloh71
	.loh AdrpAdd	Lloh68, Lloh69
	.loh AdrpAdd	Lloh66, Lloh67
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi3EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi3EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi3EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi3EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi3EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #112
	stp	x28, x27, [sp, #16]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #32]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #48]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #64]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #80]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #96]             ; 16-byte Folded Spill
	add	x29, sp, #96
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	mov	x20, x6
	stp	x5, x4, [sp]                    ; 16-byte Folded Spill
	mov	x22, x1
	mov	x23, x0
	mov	w25, #0                         ; =0x0
	mov	x24, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x6, #48]
	add	x26, x2, #4
	lsl	x8, x3, #1
	add	x27, x8, #2
	mov	x8, #4294967296                 ; =0x100000000
	orr	x28, x8, x3, lsl #33
	mov	x19, #-1792                     ; =0xfffffffffffff900
	mov	x21, #8589934592                ; =0x200000000
	b	LBB11_2
LBB11_1:                                ;   in Loop: Header=BB11_2 Depth=1
	ldp	w8, w9, [x26, #-4]
	and	w8, w8, w25
	add	w8, w9, w8
	add	x8, x28, x8
	stlr	x8, [x23]
	; InlineAsm Start
	sevl
Ltmp78:
	wfe
	ldaxr	x8, [x22]
	cmp	x27, x8, lsr #32
	b.ne	Ltmp78
	clrex
	; InlineAsm End
	add	x24, x24, w8, uxtw
	add	w25, w8, #41
	add	x26, x26, #12
	add	x27, x27, #2
	add	x28, x28, x21
	adds	x19, x19, #1
	b.hs	LBB11_4
LBB11_2:                                ; =>This Inner Loop Header: Depth=1
	cmn	x19, #1536
	b.ne	LBB11_1
; %bb.3:                                ;   in Loop: Header=BB11_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	b	LBB11_1
LBB11_4:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	str	d0, [x20, #16]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x20, #52]
	stp	xzr, xzr, [x20, #24]
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	x24, x8
	b.ne	LBB11_7
; %bb.5:
	ldr	x8, [sp]                        ; 8-byte Folded Reload
	cmp	w25, w8
	b.ne	LBB11_7
; %bb.6:
	ldp	x29, x30, [sp, #96]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #80]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #64]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #48]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #32]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #16]             ; 16-byte Folded Reload
	add	sp, sp, #112
	ret
LBB11_7:
Lloh72:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh73:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh74:
	adrp	x1, l_.str.26@PAGE
Lloh75:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh76:
	adrp	x3, l_.str.33@PAGE
Lloh77:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh76, Lloh77
	.loh AdrpAdd	Lloh74, Lloh75
	.loh AdrpAdd	Lloh72, Lloh73
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi4EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi4EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi4EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi4EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi4EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB12_3
LBB12_1:                                ;   in Loop: Header=BB12_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB12_2:                                ;   in Loop: Header=BB12_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB12_8
LBB12_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB12_6 Depth 2
	cmp	x19, #256
	b.ne	LBB12_5
; %bb.4:                                ;   in Loop: Header=BB12_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB12_5:                                ;   in Loop: Header=BB12_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp79:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp79
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB12_1
LBB12_6:                                ;   Parent Loop BB12_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB12_6
; %bb.7:                                ;   in Loop: Header=BB12_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB12_2
LBB12_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB12_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB12_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB12_11:
Lloh78:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh79:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh80:
	adrp	x1, l_.str.26@PAGE
Lloh81:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh82:
	adrp	x3, l_.str.33@PAGE
Lloh83:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh82, Lloh83
	.loh AdrpAdd	Lloh80, Lloh81
	.loh AdrpAdd	Lloh78, Lloh79
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi5EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi5EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi5EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi5EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi5EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #144
	stp	x28, x27, [sp, #48]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #64]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #80]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #96]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #112]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #128]            ; 16-byte Folded Spill
	add	x29, sp, #128
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w21, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
Lloh84:
	adrp	x8, ___stack_chk_guard@GOTPAGE
Lloh85:
	ldr	x8, [x8, ___stack_chk_guard@GOTPAGEOFF]
Lloh86:
	ldr	x8, [x8]
	str	x8, [sp, #40]
	mov	x8, #120259084316               ; =0x1c0000001c
	str	x8, [sp, #32]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w14, #12                        ; =0xc
	add	x20, sp, #32
	mov	w15, #17405                     ; =0x43fd
	movk	w15, #3, lsl #16
	mov	w16, #160                       ; =0xa0
	b	LBB13_3
LBB13_1:                                ;   in Loop: Header=BB13_3 Depth=1
	mov	w13, #-1                        ; =0xffffffff
LBB13_2:                                ;   in Loop: Header=BB13_3 Depth=1
	cmp	x12, x11
	cinc	w28, w28, eq
	add	w11, w13, w9
	cmp	w11, #1
	csinc	w11, w11, wzr, gt
	cmp	w11, #160
	csel	w11, w11, w16, lt
	str	w11, [x20, x8, lsl #2]
	add	w27, w9, w27
	add	x26, x26, w10, uxtw
	add	w21, w10, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB13_8
LBB13_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB13_6 Depth 2
	cmp	x19, #256
	b.ne	LBB13_5
; %bb.4:                                ;   in Loop: Header=BB13_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w16, #160                       ; =0xa0
	mov	w15, #17405                     ; =0x43fd
	movk	w15, #3, lsl #16
	mov	w14, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB13_5:                                ;   in Loop: Header=BB13_3 Depth=1
	madd	x8, x19, x14, x23
	ldp	w9, w10, [x8]
	ldr	w8, [x8, #8]
	and	w9, w9, w21
	add	w10, w10, w9
	lsl	x9, x22, #1
	orr	x11, x10, x22, lsl #33
	orr	x11, x11, #0x100000000
	stlr	x11, [x25]
	add	x11, x9, #2
	ldr	w9, [x20, x8, lsl #2]
	mov	x12, x9
	; InlineAsm Start
Ltmp80:
	mul	x10, x10, x15
	mul	x10, x10, x15
	mul	x10, x10, x15
	mul	x10, x10, x15
	subs	w12, w12, #1
	b.ne	Ltmp80
	; InlineAsm End
	; InlineAsm Start
	eor	x13, x24, x10
	eor	x13, x13, x10
	; InlineAsm End
	ldapr	x10, [x13]
	lsr	x12, x10, #32
	cmp	x12, x11
	b.eq	LBB13_1
LBB13_6:                                ;   Parent Loop BB13_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x13]
	cmp	x11, x10, lsr #32
	b.ne	LBB13_6
; %bb.7:                                ;   in Loop: Header=BB13_3 Depth=1
	mov	w13, #5                         ; =0x5
	b	LBB13_2
LBB13_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB13_12
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w21, w8
	b.ne	LBB13_12
; %bb.10:
	ldr	x8, [sp, #40]
Lloh87:
	adrp	x9, ___stack_chk_guard@GOTPAGE
Lloh88:
	ldr	x9, [x9, ___stack_chk_guard@GOTPAGEOFF]
Lloh89:
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB13_13
; %bb.11:
	ldp	x29, x30, [sp, #128]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #112]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #96]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #80]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #64]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #48]             ; 16-byte Folded Reload
	add	sp, sp, #144
	ret
LBB13_12:
Lloh90:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh91:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh92:
	adrp	x1, l_.str.26@PAGE
Lloh93:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh94:
	adrp	x3, l_.str.33@PAGE
Lloh95:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
LBB13_13:
	bl	___stack_chk_fail
	.loh AdrpLdrGotLdr	Lloh84, Lloh85, Lloh86
	.loh AdrpLdrGotLdr	Lloh87, Lloh88, Lloh89
	.loh AdrpAdd	Lloh94, Lloh95
	.loh AdrpAdd	Lloh92, Lloh93
	.loh AdrpAdd	Lloh90, Lloh91
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi6EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi6EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi6EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi6EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi6EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB14_3
LBB14_1:                                ;   in Loop: Header=BB14_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB14_2:                                ;   in Loop: Header=BB14_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB14_8
LBB14_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB14_6 Depth 2
	cmp	x19, #256
	b.ne	LBB14_5
; %bb.4:                                ;   in Loop: Header=BB14_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB14_5:                                ;   in Loop: Header=BB14_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x8, x8, x22, lsl #33
	orr	x8, x8, #0x100000000
	stlr	x8, [x25]
	add	x9, x9, #2
	; InlineAsm Start
	dsb	ish
	ldr	x8, [x25]
	; InlineAsm End
	mov	x10, x21
	; InlineAsm Start
Ltmp81:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp81
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB14_1
LBB14_6:                                ;   Parent Loop BB14_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB14_6
; %bb.7:                                ;   in Loop: Header=BB14_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB14_2
LBB14_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB14_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB14_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB14_11:
Lloh96:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh97:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh98:
	adrp	x1, l_.str.26@PAGE
Lloh99:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh100:
	adrp	x3, l_.str.33@PAGE
Lloh101:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh100, Lloh101
	.loh AdrpAdd	Lloh98, Lloh99
	.loh AdrpAdd	Lloh96, Lloh97
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi7EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi7EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi7EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi7EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi7EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #144
	stp	x28, x27, [sp, #48]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #64]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #80]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #96]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #112]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #128]            ; 16-byte Folded Spill
	add	x29, sp, #128
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w21, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
Lloh102:
	adrp	x8, ___stack_chk_guard@GOTPAGE
Lloh103:
	ldr	x8, [x8, ___stack_chk_guard@GOTPAGEOFF]
Lloh104:
	ldr	x8, [x8]
	str	x8, [sp, #40]
	mov	x8, #120259084316               ; =0x1c0000001c
	str	x8, [sp, #32]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w14, #12                        ; =0xc
	add	x20, sp, #32
	mov	w15, #17405                     ; =0x43fd
	movk	w15, #3, lsl #16
	mov	w16, #160                       ; =0xa0
	b	LBB15_3
LBB15_1:                                ;   in Loop: Header=BB15_3 Depth=1
	mov	w13, #-1                        ; =0xffffffff
LBB15_2:                                ;   in Loop: Header=BB15_3 Depth=1
	cmp	x12, x11
	cinc	w28, w28, eq
	add	w11, w13, w9
	cmp	w11, #1
	csinc	w11, w11, wzr, gt
	cmp	w11, #160
	csel	w11, w11, w16, lt
	str	w11, [x20, x8, lsl #2]
	add	w27, w9, w27
	add	x26, x26, w10, uxtw
	add	w21, w10, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB15_8
LBB15_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB15_6 Depth 2
	cmp	x19, #256
	b.ne	LBB15_5
; %bb.4:                                ;   in Loop: Header=BB15_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w16, #160                       ; =0xa0
	mov	w15, #17405                     ; =0x43fd
	movk	w15, #3, lsl #16
	mov	w14, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB15_5:                                ;   in Loop: Header=BB15_3 Depth=1
	madd	x8, x19, x14, x23
	ldp	w9, w10, [x8]
	ldr	w8, [x8, #8]
	and	w9, w9, w21
	add	w9, w10, w9
	lsl	x10, x22, #1
	orr	x9, x9, x22, lsl #33
	orr	x9, x9, #0x100000000
	stlr	x9, [x25]
	add	x11, x10, #2
	ldr	w9, [x20, x8, lsl #2]
	; InlineAsm Start
	dsb	ish
	ldr	x10, [x25]
	; InlineAsm End
	mov	x12, x9
	; InlineAsm Start
Ltmp82:
	mul	x10, x10, x15
	mul	x10, x10, x15
	mul	x10, x10, x15
	mul	x10, x10, x15
	subs	w12, w12, #1
	b.ne	Ltmp82
	; InlineAsm End
	; InlineAsm Start
	eor	x13, x24, x10
	eor	x13, x13, x10
	; InlineAsm End
	ldapr	x10, [x13]
	lsr	x12, x10, #32
	cmp	x12, x11
	b.eq	LBB15_1
LBB15_6:                                ;   Parent Loop BB15_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x13]
	cmp	x11, x10, lsr #32
	b.ne	LBB15_6
; %bb.7:                                ;   in Loop: Header=BB15_3 Depth=1
	mov	w13, #5                         ; =0x5
	b	LBB15_2
LBB15_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB15_12
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w21, w8
	b.ne	LBB15_12
; %bb.10:
	ldr	x8, [sp, #40]
Lloh105:
	adrp	x9, ___stack_chk_guard@GOTPAGE
Lloh106:
	ldr	x9, [x9, ___stack_chk_guard@GOTPAGEOFF]
Lloh107:
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB15_13
; %bb.11:
	ldp	x29, x30, [sp, #128]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #112]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #96]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #80]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #64]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #48]             ; 16-byte Folded Reload
	add	sp, sp, #144
	ret
LBB15_12:
Lloh108:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh109:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh110:
	adrp	x1, l_.str.26@PAGE
Lloh111:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh112:
	adrp	x3, l_.str.33@PAGE
Lloh113:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
LBB15_13:
	bl	___stack_chk_fail
	.loh AdrpLdrGotLdr	Lloh102, Lloh103, Lloh104
	.loh AdrpLdrGotLdr	Lloh105, Lloh106, Lloh107
	.loh AdrpAdd	Lloh112, Lloh113
	.loh AdrpAdd	Lloh110, Lloh111
	.loh AdrpAdd	Lloh108, Lloh109
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi8EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi8EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi8EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi8EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi8EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #160                       ; =0xa0
	b	LBB16_3
LBB16_1:                                ;   in Loop: Header=BB16_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB16_2:                                ;   in Loop: Header=BB16_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w13, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB16_8
LBB16_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB16_6 Depth 2
	cmp	x19, #256
	b.ne	LBB16_5
; %bb.4:                                ;   in Loop: Header=BB16_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w13, #160                       ; =0xa0
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB16_5:                                ;   in Loop: Header=BB16_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x8, x8, x22, lsl #33
	orr	x8, x8, #0x100000000
	stlr	x8, [x25]
	add	x9, x9, #2
	ldapr	x8, [x24]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB16_1
LBB16_6:                                ;   Parent Loop BB16_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x24]
	cmp	x9, x8, lsr #32
	b.ne	LBB16_6
; %bb.7:                                ;   in Loop: Header=BB16_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB16_2
LBB16_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB16_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB16_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB16_11:
Lloh114:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh115:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh116:
	adrp	x1, l_.str.26@PAGE
Lloh117:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh118:
	adrp	x3, l_.str.33@PAGE
Lloh119:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh118, Lloh119
	.loh AdrpAdd	Lloh116, Lloh117
	.loh AdrpAdd	Lloh114, Lloh115
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi9EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi9EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi9EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi9EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi9EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #144
	stp	x28, x27, [sp, #48]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #64]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #80]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #96]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #112]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #128]            ; 16-byte Folded Spill
	add	x29, sp, #128
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w21, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
Lloh120:
	adrp	x8, ___stack_chk_guard@GOTPAGE
Lloh121:
	ldr	x8, [x8, ___stack_chk_guard@GOTPAGEOFF]
Lloh122:
	ldr	x8, [x8]
	str	x8, [sp, #40]
	mov	x8, #120259084316               ; =0x1c0000001c
	str	x8, [sp, #32]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w14, #12                        ; =0xc
	add	x15, sp, #32
	mov	w16, #17405                     ; =0x43fd
	movk	w16, #3, lsl #16
	mov	w20, #160                       ; =0xa0
	b	LBB17_3
LBB17_1:                                ;   in Loop: Header=BB17_3 Depth=1
	mov	w12, #-1                        ; =0xffffffff
LBB17_2:                                ;   in Loop: Header=BB17_3 Depth=1
	and	x13, x19, #0x1
	cmp	x11, x10
	cinc	w28, w28, eq
	add	w27, w9, w27
	add	w9, w12, w9
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w9, w9, w20, lt
	orr	x10, x15, x13, lsl #2
	str	w9, [x10]
	add	x26, x26, w8, uxtw
	add	w21, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB17_8
LBB17_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB17_6 Depth 2
	cmp	x19, #256
	b.ne	LBB17_5
; %bb.4:                                ;   in Loop: Header=BB17_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w16, #17405                     ; =0x43fd
	movk	w16, #3, lsl #16
	add	x15, sp, #32
	mov	w14, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB17_5:                                ;   in Loop: Header=BB17_3 Depth=1
	madd	x8, x19, x14, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w21
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x10, x9, #2
	add	x9, sp, #32
	bfi	x9, x19, #2, #1
	ldr	w9, [x9]
	mov	x11, x9
	; InlineAsm Start
Ltmp83:
	mul	x8, x8, x16
	mul	x8, x8, x16
	mul	x8, x8, x16
	mul	x8, x8, x16
	subs	w11, w11, #1
	b.ne	Ltmp83
	; InlineAsm End
	; InlineAsm Start
	eor	x12, x24, x8
	eor	x12, x12, x8
	; InlineAsm End
	ldapr	x8, [x12]
	lsr	x11, x8, #32
	cmp	x11, x10
	b.eq	LBB17_1
LBB17_6:                                ;   Parent Loop BB17_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x12]
	cmp	x10, x8, lsr #32
	b.ne	LBB17_6
; %bb.7:                                ;   in Loop: Header=BB17_3 Depth=1
	mov	w12, #5                         ; =0x5
	b	LBB17_2
LBB17_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB17_12
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w21, w8
	b.ne	LBB17_12
; %bb.10:
	ldr	x8, [sp, #40]
Lloh123:
	adrp	x9, ___stack_chk_guard@GOTPAGE
Lloh124:
	ldr	x9, [x9, ___stack_chk_guard@GOTPAGEOFF]
Lloh125:
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB17_13
; %bb.11:
	ldp	x29, x30, [sp, #128]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #112]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #96]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #80]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #64]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #48]             ; 16-byte Folded Reload
	add	sp, sp, #144
	ret
LBB17_12:
Lloh126:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh127:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh128:
	adrp	x1, l_.str.26@PAGE
Lloh129:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh130:
	adrp	x3, l_.str.33@PAGE
Lloh131:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
LBB17_13:
	bl	___stack_chk_fail
	.loh AdrpLdrGotLdr	Lloh120, Lloh121, Lloh122
	.loh AdrpLdrGotLdr	Lloh123, Lloh124, Lloh125
	.loh AdrpAdd	Lloh130, Lloh131
	.loh AdrpAdd	Lloh128, Lloh129
	.loh AdrpAdd	Lloh126, Lloh127
	.cfi_endproc
                                        ; -- End function
	.section	__TEXT,__literal16,16byte_literals
	.p2align	4, 0x0                          ; -- Begin function _Z6clientILi10EEvPyS0_PK7Trafficy8ExpectedR3Job
lCPI18_0:
	.long	4294967290                      ; 0xfffffffa
	.long	4294967293                      ; 0xfffffffd
	.long	4294967295                      ; 0xffffffff
	.long	1                               ; 0x1
	.section	__TEXT,__literal8,8byte_literals
	.p2align	3, 0x0
lCPI18_1:
	.long	3                               ; 0x3
	.long	6                               ; 0x6
	.section	__TEXT,__text,regular,pure_instructions
	.globl	__Z6clientILi10EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi10EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi10EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi10EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #176
	stp	x28, x27, [sp, #80]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #96]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #112]            ; 16-byte Folded Spill
	stp	x22, x21, [sp, #128]            ; 16-byte Folded Spill
	stp	x20, x19, [sp, #144]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #160]            ; 16-byte Folded Spill
	add	x29, sp, #160
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp]                    ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	movi.2d	v0, #0000000000000000
Lloh132:
	adrp	x8, ___stack_chk_guard@GOTPAGE
Lloh133:
	ldr	x8, [x8, ___stack_chk_guard@GOTPAGEOFF]
Lloh134:
	ldr	x8, [x8]
	str	x8, [sp, #72]
	mov.d	v0[1], v0[0]
Lloh135:
	adrp	x8, lCPI18_0@PAGE
Lloh136:
	ldr	q1, [x8, lCPI18_0@PAGEOFF]
	stur	q0, [sp, #24]
	stur	q1, [sp, #40]
Lloh137:
	adrp	x8, lCPI18_1@PAGE
Lloh138:
	ldr	d0, [x8, lCPI18_1@PAGEOFF]
	str	d0, [sp, #56]
	ldp	w8, w9, [x6, #8]
                                        ; kill: def $w8 killed $w8 def $x8
	sxtw	x8, w8
	cmp	w9, #13
	b.ne	LBB18_2
; %bb.1:
Lloh139:
	adrp	x9, _chosen@PAGE
Lloh140:
	add	x9, x9, _chosen@PAGEOFF
	ldr	d0, [x9, x8, lsl #3]
	b	LBB18_3
LBB18_2:
	add	x10, sp, #24
	add	x9, x10, w9, sxtw #2
Lloh141:
	adrp	x10, __ZL7nominal@PAGE
Lloh142:
	add	x10, x10, __ZL7nominal@PAGEOFF
	sub	x9, x9, #40
	ldr	d0, [x10, x8, lsl #3]
	ld1r.2s	{ v1 }, [x9]
	add.2s	v0, v1, v0
LBB18_3:
	mov	x19, #0                         ; =0x0
	mov	w21, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	str	d0, [sp, #64]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #16]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w13, #12                        ; =0xc
	add	x14, sp, #64
	mov	w20, #17405                     ; =0x43fd
	movk	w20, #3, lsl #16
	b	LBB18_5
LBB18_4:                                ;   in Loop: Header=BB18_5 Depth=1
	cmp	x11, x9
	cinc	w28, w28, eq
	add	w27, w8, w27
	add	x26, x26, w10, uxtw
	add	w21, w10, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB18_9
LBB18_5:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB18_8 Depth 2
	cmp	x19, #256
	b.ne	LBB18_7
; %bb.6:                                ;   in Loop: Header=BB18_5 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	add	x14, sp, #64
	mov	w13, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB18_7:                                ;   in Loop: Header=BB18_5 Depth=1
	madd	x8, x19, x13, x23
	ldp	w9, w10, [x8]
	ldr	w8, [x8, #8]
	and	w9, w9, w21
	add	w10, w10, w9
	lsl	x9, x22, #1
	orr	x11, x10, x22, lsl #33
	orr	x11, x11, #0x100000000
	stlr	x11, [x25]
	add	x9, x9, #2
	ldr	w8, [x14, x8, lsl #2]
	mov	x11, x8
	; InlineAsm Start
Ltmp84:
	mul	x10, x10, x20
	mul	x10, x10, x20
	mul	x10, x10, x20
	mul	x10, x10, x20
	subs	w11, w11, #1
	b.ne	Ltmp84
	; InlineAsm End
	; InlineAsm Start
	eor	x12, x24, x10
	eor	x12, x12, x10
	; InlineAsm End
	ldapr	x10, [x12]
	lsr	x11, x10, #32
	cmp	x11, x9
	b.eq	LBB18_4
LBB18_8:                                ;   Parent Loop BB18_5 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x12]
	cmp	x9, x10, lsr #32
	b.ne	LBB18_8
	b	LBB18_4
LBB18_9:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #16]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB18_13
; %bb.10:
	ldr	x8, [sp]                        ; 8-byte Folded Reload
	cmp	w21, w8
	b.ne	LBB18_13
; %bb.11:
	ldr	x8, [sp, #72]
Lloh143:
	adrp	x9, ___stack_chk_guard@GOTPAGE
Lloh144:
	ldr	x9, [x9, ___stack_chk_guard@GOTPAGEOFF]
Lloh145:
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB18_14
; %bb.12:
	ldp	x29, x30, [sp, #160]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #144]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #128]            ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #112]            ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #96]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #80]             ; 16-byte Folded Reload
	add	sp, sp, #176
	ret
LBB18_13:
Lloh146:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh147:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh148:
	adrp	x1, l_.str.26@PAGE
Lloh149:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh150:
	adrp	x3, l_.str.33@PAGE
Lloh151:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
LBB18_14:
	bl	___stack_chk_fail
	.loh AdrpLdr	Lloh137, Lloh138
	.loh AdrpAdrp	Lloh135, Lloh137
	.loh AdrpLdr	Lloh135, Lloh136
	.loh AdrpLdrGotLdr	Lloh132, Lloh133, Lloh134
	.loh AdrpAdd	Lloh139, Lloh140
	.loh AdrpAdd	Lloh141, Lloh142
	.loh AdrpLdrGotLdr	Lloh143, Lloh144, Lloh145
	.loh AdrpAdd	Lloh150, Lloh151
	.loh AdrpAdd	Lloh148, Lloh149
	.loh AdrpAdd	Lloh146, Lloh147
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi11EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi11EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi11EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi11EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi11EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #160
	stp	x28, x27, [sp, #64]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #80]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #96]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #112]            ; 16-byte Folded Spill
	stp	x20, x19, [sp, #128]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #144]            ; 16-byte Folded Spill
	add	x29, sp, #144
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w21, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
Lloh152:
	adrp	x8, ___stack_chk_guard@GOTPAGE
Lloh153:
	ldr	x8, [x8, ___stack_chk_guard@GOTPAGEOFF]
Lloh154:
	ldr	x8, [x8]
	str	x8, [sp, #56]
	stp	xzr, xzr, [sp, #32]
	ldrsw	x8, [x6, #8]
Lloh155:
	adrp	x9, __ZL7nominal@PAGE
Lloh156:
	add	x9, x9, __ZL7nominal@PAGEOFF
	ldr	x8, [x9, x8, lsl #3]
	str	x8, [sp, #48]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w14, #12                        ; =0xc
	add	x20, sp, #48
	mov	w15, #17405                     ; =0x43fd
	movk	w15, #3, lsl #16
	b	LBB19_2
LBB19_1:                                ;   in Loop: Header=BB19_2 Depth=1
	add	w27, w8, w27
	add	x26, x26, w9, uxtw
	add	w21, w9, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB19_14
LBB19_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB19_5 Depth 2
	cmp	x19, #256
	b.ne	LBB19_4
; %bb.3:                                ;   in Loop: Header=BB19_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w15, #17405                     ; =0x43fd
	movk	w15, #3, lsl #16
	mov	w14, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB19_4:                                ;   in Loop: Header=BB19_2 Depth=1
	madd	x8, x19, x14, x23
	ldp	w9, w11, [x8]
	ldr	w10, [x8, #8]
	and	w8, w9, w21
	add	w9, w11, w8
	lsl	x8, x22, #1
	orr	x11, x9, x22, lsl #33
	orr	x11, x11, #0x100000000
	stlr	x11, [x25]
	add	x11, x8, #2
	ldr	w8, [x20, x10, lsl #2]
	mov	x12, x8
	; InlineAsm Start
Ltmp85:
	mul	x9, x9, x15
	mul	x9, x9, x15
	mul	x9, x9, x15
	mul	x9, x9, x15
	subs	w12, w12, #1
	b.ne	Ltmp85
	; InlineAsm End
	; InlineAsm Start
	eor	x13, x24, x9
	eor	x13, x13, x9
	; InlineAsm End
	ldapr	x9, [x13]
	lsr	x12, x9, #32
	cmp	x12, x11
	b.eq	LBB19_6
LBB19_5:                                ;   Parent Loop BB19_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x9, [x13]
	cmp	x11, x9, lsr #32
	b.ne	LBB19_5
LBB19_6:                                ;   in Loop: Header=BB19_2 Depth=1
	cmp	x12, x11
	cinc	w28, w28, eq
	cmp	x19, #255
	b.hi	LBB19_1
; %bb.7:                                ;   in Loop: Header=BB19_2 Depth=1
	cmp	x19, #128
	b.lo	LBB19_9
; %bb.8:                                ;   in Loop: Header=BB19_2 Depth=1
	add	x16, sp, #32
	ldr	w13, [x16, x10, lsl #2]
	add	w13, w13, w8
	str	w13, [x16, x10, lsl #2]
	add	x16, sp, #40
	ldr	w13, [x16, x10, lsl #2]
	add	w13, w13, #1
	str	w13, [x16, x10, lsl #2]
LBB19_9:                                ;   in Loop: Header=BB19_2 Depth=1
	cmp	x12, x11
	mov	w11, #5                         ; =0x5
	csinv	w11, w11, wzr, ne
	add	w11, w11, w8
	cmp	w11, #1
	csinc	w11, w11, wzr, gt
	cmp	w11, #160
	mov	w12, #160                       ; =0xa0
	csel	w11, w11, w12, lt
	str	w11, [x20, x10, lsl #2]
	cmp	x19, #255
	b.ne	LBB19_1
; %bb.10:                               ;   in Loop: Header=BB19_2 Depth=1
	ldr	w10, [sp, #40]
	cbz	w10, LBB19_12
; %bb.11:                               ;   in Loop: Header=BB19_2 Depth=1
	ldr	w11, [sp, #32]
	add	w12, w10, w10, lsr #31
	add	w11, w11, w12, asr #1
	sdiv	w10, w11, w10
	str	w10, [sp, #48]
LBB19_12:                               ;   in Loop: Header=BB19_2 Depth=1
	ldr	w10, [sp, #44]
	cbz	w10, LBB19_1
; %bb.13:                               ;   in Loop: Header=BB19_2 Depth=1
	ldr	w11, [sp, #36]
	add	w12, w10, w10, lsr #31
	add	w11, w11, w12, asr #1
	sdiv	w10, w11, w10
	str	w10, [sp, #52]
	b	LBB19_1
LBB19_14:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB19_18
; %bb.15:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w21, w8
	b.ne	LBB19_18
; %bb.16:
	ldr	x8, [sp, #56]
Lloh157:
	adrp	x9, ___stack_chk_guard@GOTPAGE
Lloh158:
	ldr	x9, [x9, ___stack_chk_guard@GOTPAGEOFF]
Lloh159:
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB19_19
; %bb.17:
	ldp	x29, x30, [sp, #144]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #128]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #112]            ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #96]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #80]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #64]             ; 16-byte Folded Reload
	add	sp, sp, #160
	ret
LBB19_18:
Lloh160:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh161:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh162:
	adrp	x1, l_.str.26@PAGE
Lloh163:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh164:
	adrp	x3, l_.str.33@PAGE
Lloh165:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
LBB19_19:
	bl	___stack_chk_fail
	.loh AdrpAdd	Lloh155, Lloh156
	.loh AdrpLdrGotLdr	Lloh152, Lloh153, Lloh154
	.loh AdrpLdrGotLdr	Lloh157, Lloh158, Lloh159
	.loh AdrpAdd	Lloh164, Lloh165
	.loh AdrpAdd	Lloh162, Lloh163
	.loh AdrpAdd	Lloh160, Lloh161
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi12EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi12EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi12EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi12EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi12EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #144
	stp	x28, x27, [sp, #48]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #64]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #80]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #96]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #112]            ; 16-byte Folded Spill
	stp	x29, x30, [sp, #128]            ; 16-byte Folded Spill
	add	x29, sp, #128
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
Lloh166:
	adrp	x8, ___stack_chk_guard@GOTPAGE
Lloh167:
	ldr	x8, [x8, ___stack_chk_guard@GOTPAGEOFF]
Lloh168:
	ldr	x8, [x8]
	str	x8, [sp, #40]
	mov	x8, #120259084316               ; =0x1c0000001c
	str	x8, [sp, #32]
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #12                        ; =0xc
	add	x20, sp, #32
	mov	w14, #17405                     ; =0x43fd
	movk	w14, #3, lsl #16
	mov	w15, #160                       ; =0xa0
	b	LBB20_3
LBB20_1:                                ;   in Loop: Header=BB20_3 Depth=1
	mov	w13, #-1                        ; =0xffffffff
LBB20_2:                                ;   in Loop: Header=BB20_3 Depth=1
	cmp	x12, x10
	cinc	w28, w28, eq
	add	w10, w13, w9
	cmp	w10, #1
	csinc	w10, w10, wzr, gt
	cmp	w10, #160
	csel	w10, w10, w15, lt
	str	w10, [x20, x8, lsl #2]
	add	w27, w9, w27
	add	x26, x26, w11, uxtw
	add	w24, w11, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB20_8
LBB20_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB20_6 Depth 2
	cmp	x19, #256
	b.ne	LBB20_5
; %bb.4:                                ;   in Loop: Header=BB20_3 Depth=1
	mov	x27, x1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w15, #160                       ; =0xa0
	mov	w14, #17405                     ; =0x43fd
	movk	w14, #3, lsl #16
	mov	x1, x27
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB20_5:                                ;   in Loop: Header=BB20_3 Depth=1
	madd	x8, x19, x21, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w24
	add	w11, w8, w9
	lsl	x8, x22, #1
	orr	x9, x11, x22, lsl #33
	orr	x9, x9, #0x100000000
	stlr	x9, [x25]
	add	x10, x8, #2
	subs	w8, w19, #1
	csel	w8, wzr, w8, lo
	umaddl	x8, w8, w21, x23
	ldr	w8, [x8, #8]
	ldr	w9, [x20, x8, lsl #2]
	mov	x12, x9
	; InlineAsm Start
Ltmp86:
	mul	x11, x11, x14
	mul	x11, x11, x14
	mul	x11, x11, x14
	mul	x11, x11, x14
	subs	w12, w12, #1
	b.ne	Ltmp86
	; InlineAsm End
	; InlineAsm Start
	eor	x13, x1, x11
	eor	x13, x13, x11
	; InlineAsm End
	ldapr	x11, [x13]
	lsr	x12, x11, #32
	cmp	x12, x10
	b.eq	LBB20_1
LBB20_6:                                ;   Parent Loop BB20_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x11, [x13]
	cmp	x10, x11, lsr #32
	b.ne	LBB20_6
; %bb.7:                                ;   in Loop: Header=BB20_3 Depth=1
	mov	w13, #5                         ; =0x5
	b	LBB20_2
LBB20_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB20_12
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w24, w8
	b.ne	LBB20_12
; %bb.10:
	ldr	x8, [sp, #40]
Lloh169:
	adrp	x9, ___stack_chk_guard@GOTPAGE
Lloh170:
	ldr	x9, [x9, ___stack_chk_guard@GOTPAGEOFF]
Lloh171:
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB20_13
; %bb.11:
	ldp	x29, x30, [sp, #128]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #112]            ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #96]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #80]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #64]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #48]             ; 16-byte Folded Reload
	add	sp, sp, #144
	ret
LBB20_12:
Lloh172:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh173:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh174:
	adrp	x1, l_.str.26@PAGE
Lloh175:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh176:
	adrp	x3, l_.str.33@PAGE
Lloh177:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
LBB20_13:
	bl	___stack_chk_fail
	.loh AdrpLdrGotLdr	Lloh166, Lloh167, Lloh168
	.loh AdrpLdrGotLdr	Lloh169, Lloh170, Lloh171
	.loh AdrpAdd	Lloh176, Lloh177
	.loh AdrpAdd	Lloh174, Lloh175
	.loh AdrpAdd	Lloh172, Lloh173
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi13EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi13EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi13EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi13EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi13EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB21_3
LBB21_1:                                ;   in Loop: Header=BB21_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB21_2:                                ;   in Loop: Header=BB21_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB21_8
LBB21_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB21_6 Depth 2
	cmp	x19, #256
	b.ne	LBB21_5
; %bb.4:                                ;   in Loop: Header=BB21_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB21_5:                                ;   in Loop: Header=BB21_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp87:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp87
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB21_1
LBB21_6:                                ;   Parent Loop BB21_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB21_6
; %bb.7:                                ;   in Loop: Header=BB21_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB21_2
LBB21_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB21_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB21_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB21_11:
Lloh178:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh179:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh180:
	adrp	x1, l_.str.26@PAGE
Lloh181:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh182:
	adrp	x3, l_.str.33@PAGE
Lloh183:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh182, Lloh183
	.loh AdrpAdd	Lloh180, Lloh181
	.loh AdrpAdd	Lloh178, Lloh179
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi14EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi14EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi14EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi14EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi14EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB22_3
LBB22_1:                                ;   in Loop: Header=BB22_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB22_2:                                ;   in Loop: Header=BB22_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB22_8
LBB22_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB22_6 Depth 2
	cmp	x19, #256
	b.ne	LBB22_5
; %bb.4:                                ;   in Loop: Header=BB22_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB22_5:                                ;   in Loop: Header=BB22_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp88:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp88
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB22_1
LBB22_6:                                ;   Parent Loop BB22_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB22_6
; %bb.7:                                ;   in Loop: Header=BB22_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB22_2
LBB22_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB22_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB22_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB22_11:
Lloh184:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh185:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh186:
	adrp	x1, l_.str.26@PAGE
Lloh187:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh188:
	adrp	x3, l_.str.33@PAGE
Lloh189:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh188, Lloh189
	.loh AdrpAdd	Lloh186, Lloh187
	.loh AdrpAdd	Lloh184, Lloh185
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi15EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi15EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi15EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi15EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi15EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB23_3
LBB23_1:                                ;   in Loop: Header=BB23_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB23_2:                                ;   in Loop: Header=BB23_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB23_8
LBB23_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB23_6 Depth 2
	cmp	x19, #256
	b.ne	LBB23_5
; %bb.4:                                ;   in Loop: Header=BB23_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB23_5:                                ;   in Loop: Header=BB23_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp89:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp89
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB23_1
LBB23_6:                                ;   Parent Loop BB23_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB23_6
; %bb.7:                                ;   in Loop: Header=BB23_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB23_2
LBB23_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB23_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB23_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB23_11:
Lloh190:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh191:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh192:
	adrp	x1, l_.str.26@PAGE
Lloh193:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh194:
	adrp	x3, l_.str.33@PAGE
Lloh195:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh194, Lloh195
	.loh AdrpAdd	Lloh192, Lloh193
	.loh AdrpAdd	Lloh190, Lloh191
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi16EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi16EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi16EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi16EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi16EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB24_3
LBB24_1:                                ;   in Loop: Header=BB24_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB24_2:                                ;   in Loop: Header=BB24_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB24_8
LBB24_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB24_6 Depth 2
	cmp	x19, #256
	b.ne	LBB24_5
; %bb.4:                                ;   in Loop: Header=BB24_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB24_5:                                ;   in Loop: Header=BB24_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp90:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp90
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB24_1
LBB24_6:                                ;   Parent Loop BB24_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB24_6
; %bb.7:                                ;   in Loop: Header=BB24_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB24_2
LBB24_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB24_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB24_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB24_11:
Lloh196:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh197:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh198:
	adrp	x1, l_.str.26@PAGE
Lloh199:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh200:
	adrp	x3, l_.str.33@PAGE
Lloh201:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh200, Lloh201
	.loh AdrpAdd	Lloh198, Lloh199
	.loh AdrpAdd	Lloh196, Lloh197
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi17EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi17EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi17EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi17EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi17EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB25_3
LBB25_1:                                ;   in Loop: Header=BB25_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB25_2:                                ;   in Loop: Header=BB25_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB25_8
LBB25_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB25_6 Depth 2
	cmp	x19, #256
	b.ne	LBB25_5
; %bb.4:                                ;   in Loop: Header=BB25_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB25_5:                                ;   in Loop: Header=BB25_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp91:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp91
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB25_1
LBB25_6:                                ;   Parent Loop BB25_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB25_6
; %bb.7:                                ;   in Loop: Header=BB25_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB25_2
LBB25_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB25_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB25_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB25_11:
Lloh202:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh203:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh204:
	adrp	x1, l_.str.26@PAGE
Lloh205:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh206:
	adrp	x3, l_.str.33@PAGE
Lloh207:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh206, Lloh207
	.loh AdrpAdd	Lloh204, Lloh205
	.loh AdrpAdd	Lloh202, Lloh203
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi18EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi18EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi18EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi18EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi18EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB26_3
LBB26_1:                                ;   in Loop: Header=BB26_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB26_2:                                ;   in Loop: Header=BB26_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB26_8
LBB26_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB26_6 Depth 2
	cmp	x19, #256
	b.ne	LBB26_5
; %bb.4:                                ;   in Loop: Header=BB26_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB26_5:                                ;   in Loop: Header=BB26_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp92:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp92
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB26_1
LBB26_6:                                ;   Parent Loop BB26_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB26_6
; %bb.7:                                ;   in Loop: Header=BB26_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB26_2
LBB26_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB26_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB26_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB26_11:
Lloh208:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh209:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh210:
	adrp	x1, l_.str.26@PAGE
Lloh211:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh212:
	adrp	x3, l_.str.33@PAGE
Lloh213:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh212, Lloh213
	.loh AdrpAdd	Lloh210, Lloh211
	.loh AdrpAdd	Lloh208, Lloh209
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6clientILi19EEvPyS0_PK7Trafficy8ExpectedR3Job ; -- Begin function _Z6clientILi19EEvPyS0_PK7Trafficy8ExpectedR3Job
	.weak_definition	__Z6clientILi19EEvPyS0_PK7Trafficy8ExpectedR3Job
	.p2align	2
__Z6clientILi19EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @_Z6clientILi19EEvPyS0_PK7Trafficy8ExpectedR3Job
	.cfi_startproc
; %bb.0:
	sub	sp, sp, #128
	stp	x28, x27, [sp, #32]             ; 16-byte Folded Spill
	stp	x26, x25, [sp, #48]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #64]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #80]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #96]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #112]            ; 16-byte Folded Spill
	add	x29, sp, #112
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	.cfi_offset w27, -88
	.cfi_offset w28, -96
	stp	x5, x4, [sp, #8]                ; 16-byte Folded Spill
	mov	x22, x3
	mov	x23, x2
	mov	x24, x1
	mov	x25, x0
	mov	x19, #0                         ; =0x0
	mov	w20, #0                         ; =0x0
	mov	x26, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
	mov	w28, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	x6, [sp, #24]                   ; 8-byte Folded Spill
	str	w8, [x6, #48]
	mov	w21, #28                        ; =0x1c
	mov	w12, #12                        ; =0xc
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w14, #160                       ; =0xa0
	b	LBB27_3
LBB27_1:                                ;   in Loop: Header=BB27_3 Depth=1
	mov	w11, #-1                        ; =0xffffffff
LBB27_2:                                ;   in Loop: Header=BB27_3 Depth=1
	cmp	x10, x9
	cinc	w28, w28, eq
	add	w27, w27, w21
	add	w9, w11, w21
	cmp	w9, #1
	csinc	w9, w9, wzr, gt
	cmp	w9, #160
	csel	w21, w9, w14, lt
	add	x26, x26, w8, uxtw
	add	w20, w8, #41
	add	x19, x19, #1
	add	x22, x22, #1
	cmp	x19, #1792
	b.eq	LBB27_8
LBB27_3:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB27_6 Depth 2
	cmp	x19, #256
	b.ne	LBB27_5
; %bb.4:                                ;   in Loop: Header=BB27_3 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w14, #160                       ; =0xa0
	mov	w13, #17405                     ; =0x43fd
	movk	w13, #3, lsl #16
	mov	w12, #12                        ; =0xc
	mov	w28, #0                         ; =0x0
	mov	w27, #0                         ; =0x0
LBB27_5:                                ;   in Loop: Header=BB27_3 Depth=1
	madd	x8, x19, x12, x23
	ldp	w9, w8, [x8]
	and	w9, w9, w20
	add	w8, w8, w9
	lsl	x9, x22, #1
	orr	x10, x8, x22, lsl #33
	orr	x10, x10, #0x100000000
	stlr	x10, [x25]
	add	x9, x9, #2
	mov	x10, x21
	; InlineAsm Start
Ltmp93:
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	mul	x8, x8, x13
	subs	w10, w10, #1
	b.ne	Ltmp93
	; InlineAsm End
	; InlineAsm Start
	eor	x11, x24, x8
	eor	x11, x11, x8
	; InlineAsm End
	ldapr	x8, [x11]
	lsr	x10, x8, #32
	cmp	x10, x9
	b.eq	LBB27_1
LBB27_6:                                ;   Parent Loop BB27_3 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x11]
	cmp	x9, x8, lsr #32
	b.ne	LBB27_6
; %bb.7:                                ;   in Loop: Header=BB27_3 Depth=1
	mov	w11, #5                         ; =0x5
	b	LBB27_2
LBB27_8:
	mov	x19, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x19
	scvtf	d0, x8
	mov	x8, #4654470214887407616        ; =0x4098000000000000
	fmov	d1, x8
	fdiv	d0, d0, d1
	ldr	x9, [sp, #24]                   ; 8-byte Folded Reload
	str	d0, [x9, #16]
	scvtf	d0, w28
	fdiv	d0, d0, d1
	scvtf	d2, w27
	fdiv	d1, d2, d1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x9, #52]
	stp	d0, d1, [x9, #24]
	ldr	x8, [sp, #16]                   ; 8-byte Folded Reload
	cmp	x26, x8
	b.ne	LBB27_11
; %bb.9:
	ldr	x8, [sp, #8]                    ; 8-byte Folded Reload
	cmp	w20, w8
	b.ne	LBB27_11
; %bb.10:
	ldp	x29, x30, [sp, #112]            ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #96]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #80]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #64]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #48]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp, #32]             ; 16-byte Folded Reload
	add	sp, sp, #128
	ret
LBB27_11:
Lloh214:
	adrp	x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGE
Lloh215:
	add	x0, x0, l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job@PAGEOFF
Lloh216:
	adrp	x1, l_.str.26@PAGE
Lloh217:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh218:
	adrp	x3, l_.str.33@PAGE
Lloh219:
	add	x3, x3, l_.str.33@PAGEOFF
	mov	w2, #139                        ; =0x8b
	bl	___assert_rtn
	.loh AdrpAdd	Lloh218, Lloh219
	.loh AdrpAdd	Lloh216, Lloh217
	.loh AdrpAdd	Lloh214, Lloh215
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE ; -- Begin function _ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	.globl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	.weak_def_can_be_hidden	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	.p2align	2
__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE: ; @_ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	.cfi_startproc
; %bb.0:
	mov	w9, #-272236544                 ; =0xefc60000
	mov	w10, #22144                     ; =0x5680
	movk	w10, #40236, lsl #16
	mov	w11, #45279                     ; =0xb0df
	movk	w11, #39176, lsl #16
	ldr	x12, [x0, #32]
	cbz	x12, LBB28_5
; %bb.1:
	ldr	x13, [x0]
	ldr	x14, [x0, #40]
	ldr	x16, [x0, #16]
	ldr	x15, [x13, #2496]
	cmp	x16, #64
	b.hs	LBB28_7
; %bb.2:
	mov	x8, #0                          ; =0x0
	mov	x17, #0                         ; =0x0
	mov	x1, #3361                       ; =0xd21
	movk	x1, #8402, lsl #16
	movk	x1, #53773, lsl #32
	movk	x1, #3360, lsl #48
	mov	w2, #624                        ; =0x270
LBB28_3:                                ; =>This Inner Loop Header: Depth=1
	mov	x3, x15
	add	x15, x15, #1
	lsr	x4, x15, #4
	umulh	x4, x4, x1
	lsr	x4, x4, #1
	msub	x15, x4, x2, x15
	ldr	w4, [x13, x3, lsl #2]
	and	w4, w4, #0x80000000
	ldr	w5, [x13, x15, lsl #2]
	and	w6, w5, #0x7ffffffe
	orr	w4, w6, w4
	add	x6, x3, #397
	lsr	x7, x6, #4
	umulh	x7, x7, x1
	lsr	x7, x7, #1
	msub	x6, x7, x2, x6
	ldr	w6, [x13, x6, lsl #2]
	tst	w5, #0x1
	csel	w5, w11, wzr, ne
	eor	w5, w5, w6
	eor	w4, w5, w4, lsr #1
	str	w4, [x13, x3, lsl #2]
	eor	w3, w4, w4, lsr #11
	and	w4, w10, w3, lsl #7
	eor	w3, w4, w3
	and	w4, w9, w3, lsl #15
	eor	w3, w4, w3
	eor	w3, w3, w3, lsr #18
	cmp	x14, x3
	b.ls	LBB28_3
; %bb.4:                                ;   in Loop: Header=BB28_3 Depth=1
	lsl	x8, x8, x16
	ldr	w4, [x0, #56]
	and	w3, w4, w3
	add	x8, x8, x3
	add	x17, x17, #1
	cmp	x17, x12
	b.ne	LBB28_3
	b	LBB28_11
LBB28_5:
	mov	x8, #0                          ; =0x0
	ldr	x14, [x0, #24]
	cmp	x12, x14
	b.lo	LBB28_12
LBB28_6:
	mov	x0, x8
	ret
LBB28_7:
	mov	x8, #0                          ; =0x0
	mov	x16, #3361                      ; =0xd21
	movk	x16, #8402, lsl #16
	movk	x16, #53773, lsl #32
	movk	x16, #3360, lsl #48
	mov	w17, #624                       ; =0x270
LBB28_8:                                ; =>This Inner Loop Header: Depth=1
	mov	x1, x15
	add	x15, x15, #1
	lsr	x2, x15, #4
	umulh	x2, x2, x16
	lsr	x2, x2, #1
	msub	x15, x2, x17, x15
	ldr	w2, [x13, x1, lsl #2]
	and	w2, w2, #0x80000000
	ldr	w3, [x13, x15, lsl #2]
	and	w4, w3, #0x7ffffffe
	orr	w2, w4, w2
	add	x4, x1, #397
	lsr	x5, x4, #4
	umulh	x5, x5, x16
	lsr	x5, x5, #1
	msub	x4, x5, x17, x4
	ldr	w4, [x13, x4, lsl #2]
	tst	w3, #0x1
	csel	w3, w11, wzr, ne
	eor	w3, w3, w4
	eor	w2, w3, w2, lsr #1
	str	w2, [x13, x1, lsl #2]
	eor	w1, w2, w2, lsr #11
	and	w2, w10, w1, lsl #7
	eor	w1, w2, w1
	and	w2, w9, w1, lsl #15
	eor	w1, w2, w1
	eor	w1, w1, w1, lsr #18
	cmp	x14, x1
	b.ls	LBB28_8
; %bb.9:                                ;   in Loop: Header=BB28_8 Depth=1
	add	x8, x8, #1
	cmp	x8, x12
	b.ne	LBB28_8
; %bb.10:
	ldr	w8, [x0, #56]
	and	w8, w8, w1
LBB28_11:
	str	x15, [x13, #2496]
	ldr	x14, [x0, #24]
	cmp	x12, x14
	b.hs	LBB28_6
LBB28_12:
	ldr	x13, [x0]
	ldr	x15, [x0, #48]
	ldr	x17, [x0, #16]
	ldr	x16, [x13, #2496]
	cmp	x17, #63
	b.hs	LBB28_17
; %bb.13:
	add	x17, x17, #1
	mov	x1, #3361                       ; =0xd21
	movk	x1, #8402, lsl #16
	movk	x1, #53773, lsl #32
	movk	x1, #3360, lsl #48
	mov	w2, #624                        ; =0x270
LBB28_14:                               ; =>This Inner Loop Header: Depth=1
	mov	x3, x16
	add	x16, x16, #1
	lsr	x4, x16, #4
	umulh	x4, x4, x1
	lsr	x4, x4, #1
	msub	x16, x4, x2, x16
	ldr	w4, [x13, x3, lsl #2]
	and	w4, w4, #0x80000000
	ldr	w5, [x13, x16, lsl #2]
	and	w6, w5, #0x7ffffffe
	orr	w4, w6, w4
	add	x6, x3, #397
	lsr	x7, x6, #4
	umulh	x7, x7, x1
	lsr	x7, x7, #1
	msub	x6, x7, x2, x6
	ldr	w6, [x13, x6, lsl #2]
	tst	w5, #0x1
	csel	w5, w11, wzr, ne
	eor	w5, w5, w6
	eor	w4, w5, w4, lsr #1
	str	w4, [x13, x3, lsl #2]
	eor	w3, w4, w4, lsr #11
	and	w4, w10, w3, lsl #7
	eor	w3, w4, w3
	and	w4, w9, w3, lsl #15
	eor	w3, w4, w3
	eor	w3, w3, w3, lsr #18
	cmp	x15, x3
	b.ls	LBB28_14
; %bb.15:                               ;   in Loop: Header=BB28_14 Depth=1
	lsl	x8, x8, x17
	ldr	w4, [x0, #60]
	and	w3, w4, w3
	add	x8, x8, x3
	add	x12, x12, #1
	cmp	x12, x14
	b.ne	LBB28_14
; %bb.16:
	str	x16, [x13, #2496]
	mov	x0, x8
	ret
LBB28_17:
	mov	x8, #3361                       ; =0xd21
	movk	x8, #8402, lsl #16
	movk	x8, #53773, lsl #32
	movk	x8, #3360, lsl #48
	mov	w17, #624                       ; =0x270
LBB28_18:                               ; =>This Inner Loop Header: Depth=1
	mov	x1, x16
	add	x16, x16, #1
	lsr	x2, x16, #4
	umulh	x2, x2, x8
	lsr	x2, x2, #1
	msub	x16, x2, x17, x16
	ldr	w2, [x13, x1, lsl #2]
	and	w2, w2, #0x80000000
	ldr	w3, [x13, x16, lsl #2]
	and	w4, w3, #0x7ffffffe
	orr	w2, w4, w2
	add	x4, x1, #397
	lsr	x5, x4, #4
	umulh	x5, x5, x8
	lsr	x5, x5, #1
	msub	x4, x5, x17, x4
	ldr	w4, [x13, x4, lsl #2]
	tst	w3, #0x1
	csel	w3, w11, wzr, ne
	eor	w3, w3, w4
	eor	w2, w3, w2, lsr #1
	str	w2, [x13, x1, lsl #2]
	eor	w1, w2, w2, lsr #11
	and	w2, w10, w1, lsl #7
	eor	w1, w2, w1
	and	w2, w9, w1, lsl #15
	eor	w1, w2, w1
	eor	w1, w1, w1, lsr #18
	cmp	x15, x1
	b.ls	LBB28_18
; %bb.19:                               ;   in Loop: Header=BB28_18 Depth=1
	add	x12, x12, #1
	cmp	x12, x14
	b.ne	LBB28_18
; %bb.20:
	ldr	w8, [x0, #60]
	and	w8, w8, w1
	str	x16, [x13, #2496]
	mov	x0, x8
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function _ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_0EEEEEPvS9_
__ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_0EEEEEPvS9_: ; @"_ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_0EEEEEPvS9_"
Lfunc_begin2:
	.cfi_startproc
	.cfi_personality 155, ___gxx_personality_v0
	.cfi_lsda 16, Lexception2
; %bb.0:
	sub	sp, sp, #80
	stp	x24, x23, [sp, #16]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #32]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #48]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #64]             ; 16-byte Folded Spill
	add	x29, sp, #64
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	mov	x19, x0
	str	x0, [sp, #8]
Ltmp69:
	bl	__ZNSt3__119__thread_local_dataEv
Ltmp70:
; %bb.1:
	ldr	x1, [x19]
	str	xzr, [x19]
	ldr	x0, [x0]
Ltmp71:
	bl	_pthread_setspecific
Ltmp72:
; %bb.2:
	ldr	x8, [x19, #8]
	ldp	x21, x22, [x8]
	cmp	x21, x22
	b.eq	LBB29_6
; %bb.3:
	mov	x20, #0                         ; =0x0
Lloh220:
	adrp	x23, __ZL5funcs@PAGE
Lloh221:
	add	x23, x23, __ZL5funcs@PAGEOFF
LBB29_4:                                ; =>This Inner Loop Header: Depth=1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x21, #40]
	ldrsw	x8, [x21, #8]
	ldr	x8, [x23, x8, lsl #3]
	ldp	x9, x10, [x19, #16]
	ldr	x0, [x9]
	ldr	x1, [x10]
	ldr	x9, [x19, #32]
	ldr	x2, [x9]
Ltmp74:
	mov	x3, x20
	blr	x8
Ltmp75:
; %bb.5:                                ;   in Loop: Header=BB29_4 Depth=1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x21, #44]
	add	x20, x20, #1792
	add	x21, x21, #56
	cmp	x21, x22
	b.ne	LBB29_4
LBB29_6:
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB29_8
; %bb.7:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB29_8:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, #0                          ; =0x0
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	add	sp, sp, #80
	ret
LBB29_9:
Ltmp73:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_0EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
LBB29_10:
Ltmp76:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_0EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
	.loh AdrpAdd	Lloh220, Lloh221
Lfunc_end2:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table29:
Lexception2:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end2-Lcst_begin2
Lcst_begin2:
	.uleb128 Ltmp69-Lfunc_begin2            ; >> Call Site 1 <<
	.uleb128 Ltmp72-Ltmp69                  ;   Call between Ltmp69 and Ltmp72
	.uleb128 Ltmp73-Lfunc_begin2            ;     jumps to Ltmp73
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp74-Lfunc_begin2            ; >> Call Site 2 <<
	.uleb128 Ltmp75-Ltmp74                  ;   Call between Ltmp74 and Ltmp75
	.uleb128 Ltmp76-Lfunc_begin2            ;     jumps to Ltmp76
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp75-Lfunc_begin2            ; >> Call Site 3 <<
	.uleb128 Lfunc_end2-Ltmp75              ;   Call between Ltmp75 and Lfunc_end2
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
Lcst_end2:
	.p2align	2, 0x0
                                        ; -- End function
	.section	__TEXT,__text,regular,pure_instructions
	.p2align	2                               ; -- Begin function _ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_0EEENS3_IS7_EEED1B9nqe210106Ev
__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_0EEENS3_IS7_EEED1B9nqe210106Ev: ; @"_ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_0EEENS3_IS7_EEED1B9nqe210106Ev"
	.cfi_startproc
; %bb.0:
	stp	x20, x19, [sp, #-32]!           ; 16-byte Folded Spill
	stp	x29, x30, [sp, #16]             ; 16-byte Folded Spill
	add	x29, sp, #16
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	ldr	x19, [x0]
	str	xzr, [x0]
	cbz	x19, LBB30_4
; %bb.1:
	mov	x20, x0
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB30_3
; %bb.2:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB30_3:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, x20
LBB30_4:
	ldp	x29, x30, [sp, #16]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp], #32             ; 16-byte Folded Reload
	ret
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev ; -- Begin function _ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	.globl	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	.weak_def_can_be_hidden	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	.p2align	2
__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev: ; @_ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	.cfi_startproc
; %bb.0:
	mov	x8, x0
	ldr	x0, [x0]
	str	xzr, [x8]
	cbz	x0, LBB31_2
; %bb.1:
	stp	x20, x19, [sp, #-32]!           ; 16-byte Folded Spill
	stp	x29, x30, [sp, #16]             ; 16-byte Folded Spill
	add	x29, sp, #16
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	mov	x19, x8
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
	mov	x8, x19
	ldp	x29, x30, [sp, #16]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp], #32             ; 16-byte Folded Reload
LBB31_2:
	mov	x0, x8
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function _ZL6serverILi24ELin1EEvPyS0_PKjy
__ZL6serverILi24ELin1EEvPyS0_PKjy:      ; @_ZL6serverILi24ELin1EEvPyS0_PKjy
	.cfi_startproc
; %bb.0:
	cmn	x3, #1793
	b.hi	LBB32_5
; %bb.1:
	add	x8, x3, #1791
	mov	w9, #1                          ; =0x1
	mov	x10, #8589934592                ; =0x200000000
LBB32_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB32_3 Depth 2
	orr	x12, x9, x3, lsl #1
LBB32_3:                                ;   Parent Loop BB32_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x11, [x0]
	cmp	x12, x11, lsr #32
	b.ne	LBB32_3
; %bb.4:                                ;   in Loop: Header=BB32_2 Depth=1
	; InlineAsm Start
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	; InlineAsm End
	mov	w11, w11
	orr	x11, x11, x3, lsl #33
	add	x11, x11, x10
	stlr	x11, [x1]
	cmp	x3, x8
	add	x3, x3, #1
	b.ne	LBB32_2
LBB32_5:
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function _ZL6serverILi44ELin1EEvPyS0_PKjy
__ZL6serverILi44ELin1EEvPyS0_PKjy:      ; @_ZL6serverILi44ELin1EEvPyS0_PKjy
	.cfi_startproc
; %bb.0:
	cmn	x3, #1793
	b.hi	LBB33_5
; %bb.1:
	add	x8, x3, #1791
	mov	w9, #1                          ; =0x1
	mov	x10, #8589934592                ; =0x200000000
LBB33_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB33_3 Depth 2
	orr	x12, x9, x3, lsl #1
LBB33_3:                                ;   Parent Loop BB33_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x11, [x0]
	cmp	x12, x11, lsr #32
	b.ne	LBB33_3
; %bb.4:                                ;   in Loop: Header=BB33_2 Depth=1
	; InlineAsm Start
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	; InlineAsm End
	mov	w11, w11
	orr	x11, x11, x3, lsl #33
	add	x11, x11, x10
	stlr	x11, [x1]
	cmp	x3, x8
	add	x3, x3, #1
	b.ne	LBB33_2
LBB33_5:
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function _ZL6serverILi56ELin1EEvPyS0_PKjy
__ZL6serverILi56ELin1EEvPyS0_PKjy:      ; @_ZL6serverILi56ELin1EEvPyS0_PKjy
	.cfi_startproc
; %bb.0:
	cmn	x3, #1793
	b.hi	LBB34_5
; %bb.1:
	add	x8, x3, #1791
	mov	w9, #1                          ; =0x1
	mov	x10, #8589934592                ; =0x200000000
LBB34_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB34_3 Depth 2
	orr	x12, x9, x3, lsl #1
LBB34_3:                                ;   Parent Loop BB34_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x11, [x0]
	cmp	x12, x11, lsr #32
	b.ne	LBB34_3
; %bb.4:                                ;   in Loop: Header=BB34_2 Depth=1
	; InlineAsm Start
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	; InlineAsm End
	mov	w11, w11
	orr	x11, x11, x3, lsl #33
	add	x11, x11, x10
	stlr	x11, [x1]
	cmp	x3, x8
	add	x3, x3, #1
	b.ne	LBB34_2
LBB34_5:
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function _ZL6serverILi112ELin1EEvPyS0_PKjy
__ZL6serverILi112ELin1EEvPyS0_PKjy:     ; @_ZL6serverILi112ELin1EEvPyS0_PKjy
	.cfi_startproc
; %bb.0:
	cmn	x3, #1793
	b.hi	LBB35_5
; %bb.1:
	add	x8, x3, #1791
	mov	w9, #1                          ; =0x1
	mov	x10, #8589934592                ; =0x200000000
LBB35_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB35_3 Depth 2
	orr	x12, x9, x3, lsl #1
LBB35_3:                                ;   Parent Loop BB35_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x11, [x0]
	cmp	x12, x11, lsr #32
	b.ne	LBB35_3
; %bb.4:                                ;   in Loop: Header=BB35_2 Depth=1
	; InlineAsm Start
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	ldr	w11, [x2, w11, uxtw #2]
	; InlineAsm End
	mov	w11, w11
	orr	x11, x11, x3, lsl #33
	add	x11, x11, x10
	stlr	x11, [x1]
	cmp	x3, x8
	add	x3, x3, #1
	b.ne	LBB35_2
LBB35_5:
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function main.cold.1
_main.cold.1:                           ; @main.cold.1
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
Lloh222:
	adrp	x0, l___func__.main@PAGE
Lloh223:
	add	x0, x0, l___func__.main@PAGEOFF
Lloh224:
	adrp	x1, l_.str.26@PAGE
Lloh225:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh226:
	adrp	x3, l_.str.29@PAGE
Lloh227:
	add	x3, x3, l_.str.29@PAGEOFF
	mov	w2, #151                        ; =0x97
	bl	___assert_rtn
	.loh AdrpAdd	Lloh226, Lloh227
	.loh AdrpAdd	Lloh224, Lloh225
	.loh AdrpAdd	Lloh222, Lloh223
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function main.cold.2
_main.cold.2:                           ; @main.cold.2
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
Lloh228:
	adrp	x0, l___func__.main@PAGE
Lloh229:
	add	x0, x0, l___func__.main@PAGEOFF
Lloh230:
	adrp	x1, l_.str.26@PAGE
Lloh231:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh232:
	adrp	x3, l_.str.28@PAGE
Lloh233:
	add	x3, x3, l_.str.28@PAGEOFF
	mov	w2, #148                        ; =0x94
	bl	___assert_rtn
	.loh AdrpAdd	Lloh232, Lloh233
	.loh AdrpAdd	Lloh230, Lloh231
	.loh AdrpAdd	Lloh228, Lloh229
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function main.cold.3
_main.cold.3:                           ; @main.cold.3
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
Lloh234:
	adrp	x0, l___func__.main@PAGE
Lloh235:
	add	x0, x0, l___func__.main@PAGEOFF
Lloh236:
	adrp	x1, l_.str.26@PAGE
Lloh237:
	add	x1, x1, l_.str.26@PAGEOFF
Lloh238:
	adrp	x3, l_.str.27@PAGE
Lloh239:
	add	x3, x3, l_.str.27@PAGEOFF
	mov	w2, #145                        ; =0x91
	bl	___assert_rtn
	.loh AdrpAdd	Lloh238, Lloh239
	.loh AdrpAdd	Lloh236, Lloh237
	.loh AdrpAdd	Lloh234, Lloh235
	.cfi_endproc
                                        ; -- End function
	.section	__TEXT,__cstring,cstring_literals
l_.str:                                 ; @.str
	.asciz	"small"

l_.str.1:                               ; @.str.1
	.asciz	"large"

l_.str.2:                               ; @.str.2
	.asciz	"slowblock"

l_.str.3:                               ; @.str.3
	.asciz	"fastblock"

l_.str.4:                               ; @.str.4
	.asciz	"coin"

l_.str.5:                               ; @.str.5
	.asciz	"rare"

	.section	__DATA,__data
	.globl	_pname                          ; @pname
	.p2align	3, 0x0
_pname:
	.quad	l_.str
	.quad	l_.str.1
	.quad	l_.str.2
	.quad	l_.str.3
	.quad	l_.str.4
	.quad	l_.str.5

	.section	__TEXT,__cstring,cstring_literals
l_.str.6:                               ; @.str.6
	.asciz	"plain"

l_.str.7:                               ; @.str.7
	.asciz	"yield"

l_.str.8:                               ; @.str.8
	.asciz	"exp"

l_.str.9:                               ; @.str.9
	.asciz	"wfe"

l_.str.10:                              ; @.str.10
	.asciz	"blind"

l_.str.11:                              ; @.str.11
	.asciz	"class"

l_.str.12:                              ; @.str.12
	.asciz	"blindDSB"

l_.str.13:                              ; @.str.13
	.asciz	"classDSB"

l_.str.14:                              ; @.str.14
	.asciz	"plainMonitor"

l_.str.15:                              ; @.str.15
	.asciz	"sham"

l_.str.16:                              ; @.str.16
	.asciz	"fixed"

l_.str.17:                              ; @.str.17
	.asciz	"freeze"

l_.str.18:                              ; @.str.18
	.asciz	"prior"

l_.str.19:                              ; @.str.19
	.asciz	"oracleGrid"

l_.str.20:                              ; @.str.20
	.asciz	"m6"

l_.str.21:                              ; @.str.21
	.asciz	"m3"

l_.str.22:                              ; @.str.22
	.asciz	"m1"

l_.str.23:                              ; @.str.23
	.asciz	"p1"

l_.str.24:                              ; @.str.24
	.asciz	"p3"

l_.str.25:                              ; @.str.25
	.asciz	"p6"

	.section	__DATA,__data
	.globl	_cname                          ; @cname
	.p2align	3, 0x0
_cname:
	.quad	l_.str.6
	.quad	l_.str.7
	.quad	l_.str.8
	.quad	l_.str.9
	.quad	l_.str.10
	.quad	l_.str.11
	.quad	l_.str.12
	.quad	l_.str.13
	.quad	l_.str.14
	.quad	l_.str.15
	.quad	l_.str.16
	.quad	l_.str.17
	.quad	l_.str.18
	.quad	l_.str.19
	.quad	l_.str.20
	.quad	l_.str.21
	.quad	l_.str.22
	.quad	l_.str.23
	.quad	l_.str.24
	.quad	l_.str.25

	.globl	_chosen                         ; @chosen
.zerofill __DATA,__common,_chosen,32,4
	.section	__TEXT,__cstring,cstring_literals
l___func__.main:                        ; @__func__.main
	.asciz	"main"

l_.str.26:                              ; @.str.26
	.asciz	"waiter.cc"

l_.str.27:                              ; @.str.27
	.asciz	"argc==3||argc==11"

	.section	__TEXT,__const
	.p2align	2, 0x0                          ; @_ZL7nominal
__ZL7nominal:
	.long	29                              ; 0x1d
	.long	37                              ; 0x25
	.long	34                              ; 0x22
	.long	52                              ; 0x34
	.long	38                              ; 0x26
	.long	61                              ; 0x3d
	.long	56                              ; 0x38
	.long	103                             ; 0x67

	.section	__TEXT,__cstring,cstring_literals
l_.str.28:                              ; @.str.28
	.asciz	"d>0&&d<160"

l_.str.29:                              ; @.str.29
	.asciz	"trials<=32"

	.section	__TEXT,__const
	.p2align	2, 0x0                          ; @_ZL4lens
__ZL4lens:
	.long	24                              ; 0x18
	.long	44                              ; 0x2c
	.long	56                              ; 0x38
	.long	112                             ; 0x70

.zerofill __DATA,__bss,__ZL4page,16384,14 ; @_ZL4page
	.section	__DATA,__const
	.p2align	3, 0x0                          ; @_ZL5calls
__ZL5calls:
	.quad	__Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi1EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi2EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi3EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi4EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi5EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi6EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi7EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi8EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi9EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi10EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi11EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi12EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi13EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi14EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi15EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi16EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi17EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi18EEvPyS0_PK7Trafficy8ExpectedR3Job
	.quad	__Z6clientILi19EEvPyS0_PK7Trafficy8ExpectedR3Job

	.section	__TEXT,__cstring,cstring_literals
l_.str.30:                              ; @.str.30
	.asciz	"seed,trial,pattern,steps,tail,method,ns,hit,wait,r0,r1,s0,s1"

l_.str.31:                              ; @.str.31
	.asciz	"%u,%d,%s,%d,%d,%s,%.5f,%.5f,%.5f,%u,%u,%u,%u\n"

l_.str.32:                              ; @.str.32
	.asciz	"vector"

l___func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job: ; @__func__._Z6clientILi0EEvPyS0_PK7Trafficy8ExpectedR3Job
	.asciz	"client"

l_.str.33:                              ; @.str.33
	.asciz	"sum==expected.sum&&next==expected.last"

l_.str.34:                              ; @.str.34
	.asciz	"thread constructor failed"

	.section	__DATA,__const
	.p2align	3, 0x0                          ; @_ZL5funcs
__ZL5funcs:
	.quad	__ZL6serverILi24ELin1EEvPyS0_PKjy
	.quad	__ZL6serverILi44ELin1EEvPyS0_PKjy
	.quad	__ZL6serverILi56ELin1EEvPyS0_PKjy
	.quad	__ZL6serverILi112ELin1EEvPyS0_PKjy

.subsections_via_symbols
