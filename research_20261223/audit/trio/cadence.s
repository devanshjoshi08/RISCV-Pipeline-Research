	.build_version macos, 26, 0	sdk_version 26, 5
	.section	__TEXT,__literal16,16byte_literals
	.p2align	4, 0x0                          ; -- Begin function main
lCPI0_0:
	.quad	0                               ; 0x0
	.quad	9223372036854775807             ; 0x7fffffffffffffff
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
	sub	sp, sp, #3200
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
	cmp	w0, #3
	b.ne	LBB0_75
; %bb.1:
	mov	x20, x1
	add	x27, sp, #616
	ldr	x0, [x1, #8]
	bl	_atoi
	mov	x26, x0
	ldr	x0, [x20, #16]
	bl	_atoi
	str	w0, [sp, #164]                  ; 4-byte Folded Spill
	mov	w8, #1                          ; =0x1
	mov	w9, #35173                      ; =0x8965
	movk	w9, #27655, lsl #16
	add	x10, sp, #648
	mov	x11, x26
LBB0_2:                                 ; =>This Inner Loop Header: Depth=1
	eor	w11, w11, w11, lsr #30
	madd	w11, w11, w9, w8
	str	w11, [x10, x8, lsl #2]
	add	x8, x8, #1
	cmp	x8, #624
	b.ne	LBB0_2
; %bb.3:
	and	w8, w26, #0x80000000
	ldr	w13, [sp, #652]
	ldr	w14, [sp, #656]
	and	w9, w13, #0x7ffffffe
	orr	w8, w9, w8
	ldr	w9, [sp, #2236]
	tst	w13, #0x1
	mov	w12, #45279                     ; =0xb0df
	movk	w12, #39176, lsl #16
	csel	w10, w12, wzr, ne
	eor	w9, w10, w9
	eor	w15, w9, w8, lsr #1
	eor	w9, w15, w15, lsr #11
	mov	w8, #22144                      ; =0x5680
	movk	w8, #40236, lsl #16
	and	w10, w8, w9, lsl #7
	eor	w10, w10, w9
	mov	w9, #-272236544                 ; =0xefc60000
	and	w11, w9, w10, lsl #15
	eor	w10, w11, w10
	eor	w16, w10, w10, lsr #18
	lsr	w11, w16, #1
	mov	w10, #8341                      ; =0x2095
	movk	w10, #2383, lsl #16
	umull	x11, w11, w10
	lsr	x17, x11, #33
	mov	w11, #110                       ; =0x6e
	msub	w16, w17, w11, w16
	lsl	w16, w16, #4
	and	w13, w13, #0x80000000
	and	w17, w14, #0x7ffffffe
	orr	w17, w17, w13
	ldr	w13, [sp, #2240]
	tst	w14, #0x1
	csel	w0, w12, wzr, ne
	eor	w0, w0, w13
Lloh0:
	adrp	x13, __ZL4room@PAGE
Lloh1:
	add	x13, x13, __ZL4room@PAGEOFF
	add	x16, x13, w16, uxtw #3
	add	x16, x16, #8, lsl #12           ; =32768
	eor	w17, w0, w17, lsr #1
	str	w15, [sp, #648]
	str	w17, [sp, #652]
	eor	w15, w17, w17, lsr #11
	and	w17, w8, w15, lsl #7
	eor	w15, w17, w15
	and	w17, w9, w15, lsl #15
	eor	w15, w17, w15
	eor	w15, w15, w15, lsr #18
	lsr	w17, w15, #1
	umull	x17, w17, w10
	lsr	x17, x17, #33
	msub	w15, w17, w11, w15
	lsl	w15, w15, #4
	add	x15, x13, w15, uxtw #3
	str	x16, [sp, #616]
	str	x15, [sp, #624]
	and	w14, w14, #0x80000000
	ldr	w15, [sp, #660]
	ldr	w16, [sp, #664]
	and	w17, w15, #0x7ffffffe
	orr	w14, w17, w14
	ldr	w17, [sp, #2244]
	tst	w15, #0x1
	csel	w0, w12, wzr, ne
	eor	w17, w0, w17
	eor	w14, w17, w14, lsr #1
	eor	w17, w14, w14, lsr #11
	and	w0, w8, w17, lsl #7
	eor	w17, w0, w17
	and	w0, w9, w17, lsl #15
	eor	w17, w0, w17
	eor	w17, w17, w17, lsr #18
	lsr	w0, w17, #1
	umull	x0, w0, w10
	lsr	x0, x0, #33
	msub	w17, w0, w11, w17
	and	w15, w15, #0x80000000
	and	w0, w16, #0x7ffffffe
	orr	w15, w0, w15
	lsl	w17, w17, #4
	add	x17, x13, w17, uxtw #3
	add	x17, x17, #12, lsl #12          ; =49152
	tst	w16, #0x1
	ldr	w16, [sp, #2248]
	csel	w12, w12, wzr, ne
	eor	w12, w12, w16
	eor	w12, w12, w15, lsr #1
	str	w14, [sp, #656]
	str	w12, [sp, #660]
	eor	w12, w12, w12, lsr #11
	mov	w14, #4                         ; =0x4
	str	x14, [sp, #3144]
	and	w8, w8, w12, lsl #7
	eor	w8, w8, w12
	and	w9, w9, w8, lsl #15
	eor	w8, w9, w8
	eor	w8, w8, w8, lsr #18
	lsr	w9, w8, #1
	umull	x9, w9, w10
	lsr	x9, x9, #33
	msub	w8, w9, w11, w8
	lsl	w8, w8, #4
	add	x8, x13, w8, uxtw #3
	add	x8, x8, #4, lsl #12             ; =16384
	str	x17, [sp, #632]
	str	x8, [sp, #640]
	str	xzr, [sp, #600]
	str	xzr, [sp, #592]
	str	xzr, [sp, #608]
	ldr	w8, [sp, #164]                  ; 4-byte Folded Reload
	cbz	w8, LBB0_42
; %bb.4:
	str	x26, [sp, #136]                 ; 8-byte Folded Spill
	mov	w25, #0                         ; =0x0
	mov	x23, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x23, #3276, lsl #48
	mov	x10, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x10, #52429
Lloh2:
	adrp	x8, lCPI0_0@PAGE
Lloh3:
	ldr	q0, [x8, lCPI0_0@PAGEOFF]
	str	q0, [sp, #144]                  ; 16-byte Folded Spill
	b	LBB0_7
LBB0_5:                                 ;   in Loop: Header=BB0_7 Depth=1
	mov	x10, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x10, #52429
LBB0_6:                                 ;   in Loop: Header=BB0_7 Depth=1
	add	w25, w25, #1
	ldr	w8, [sp, #164]                  ; 4-byte Folded Reload
	cmp	w25, w8
	b.eq	LBB0_36
LBB0_7:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB0_9 Depth 2
                                        ;       Child Loop BB0_11 Depth 3
                                        ;         Child Loop BB0_13 Depth 4
                                        ;     Child Loop BB0_31 Depth 2
	mov	x9, #0                          ; =0x0
	ldr	x27, [sp, #600]
	ldr	x8, [sp, #592]
	sub	x8, x27, x8
	asr	x8, x8, #2
	mul	x8, x8, x10
	str	x8, [sp, #168]                  ; 8-byte Folded Spill
	b	LBB0_9
LBB0_8:                                 ;   in Loop: Header=BB0_9 Depth=2
	ldr	x9, [sp, #176]                  ; 8-byte Folded Reload
	add	x9, x9, #4
	cmp	x9, #36
	b.eq	LBB0_27
LBB0_9:                                 ;   Parent Loop BB0_7 Depth=1
                                        ; =>  This Loop Header: Depth=2
                                        ;       Child Loop BB0_11 Depth 3
                                        ;         Child Loop BB0_13 Depth 4
	mov	x11, #0                         ; =0x0
Lloh4:
	adrp	x8, __ZL7clients@PAGE
Lloh5:
	add	x8, x8, __ZL7clients@PAGEOFF
	str	x9, [sp, #176]                  ; 8-byte Folded Spill
	ldr	w19, [x8, x9]
	b	LBB0_11
LBB0_10:                                ;   in Loop: Header=BB0_11 Depth=3
	ldr	x11, [sp, #184]                 ; 8-byte Folded Reload
	add	x11, x11, #4
	cmp	x11, #12
	b.eq	LBB0_8
LBB0_11:                                ;   Parent Loop BB0_7 Depth=1
                                        ;     Parent Loop BB0_9 Depth=2
                                        ; =>    This Loop Header: Depth=3
                                        ;         Child Loop BB0_13 Depth 4
	mov	w20, #0                         ; =0x0
Lloh6:
	adrp	x8, __ZL7servers@PAGE
Lloh7:
	add	x8, x8, __ZL7servers@PAGEOFF
	str	x11, [sp, #184]                 ; 8-byte Folded Spill
	ldr	w24, [x8, x11]
	b	LBB0_13
LBB0_12:                                ;   in Loop: Header=BB0_13 Depth=4
	stp	w25, w20, [x26]
	mov	w8, #8                          ; =0x8
	stp	w8, w24, [x26, #8]
	add	x27, x26, #20
	str	w19, [x26, #16]
	str	x27, [sp, #600]
	add	w20, w20, #1
	cmp	w20, #30
	b.eq	LBB0_10
LBB0_13:                                ;   Parent Loop BB0_7 Depth=1
                                        ;     Parent Loop BB0_9 Depth=2
                                        ;       Parent Loop BB0_11 Depth=3
                                        ; =>      This Inner Loop Header: Depth=4
	ldr	x28, [sp, #608]
	cmp	x27, x28
	b.hs	LBB0_15
; %bb.14:                               ;   in Loop: Header=BB0_13 Depth=4
	stp	w25, w20, [x27]
	mov	w8, #1                          ; =0x1
	stp	w8, w24, [x27, #8]
	add	x26, x27, #20
	str	w19, [x27, #16]
	str	x26, [sp, #600]
	cmp	x26, x28
	b.lo	LBB0_12
	b	LBB0_21
LBB0_15:                                ;   in Loop: Header=BB0_13 Depth=4
	ldr	x21, [sp, #592]
	sub	x22, x27, x21
	asr	x8, x22, #2
	mov	x9, #1                          ; =0x1
	madd	x8, x8, x10, x9
	cmp	x8, x23
	b.hi	LBB0_34
; %bb.16:                               ;   in Loop: Header=BB0_13 Depth=4
	sub	x9, x28, x21
	asr	x9, x9, #2
	mul	x9, x9, x10
	lsl	x10, x9, #1
	cmp	x10, x8
	csel	x8, x10, x8, hi
	mov	x10, #7378697629483820646       ; =0x6666666666666666
	movk	x10, #1638, lsl #48
	cmp	x9, x10
	csel	x26, x8, x23, lo
	cmp	x26, x23
	b.hi	LBB0_35
; %bb.17:                               ;   in Loop: Header=BB0_13 Depth=4
	add	x8, x26, x26, lsl #2
	lsl	x0, x8, #2
Ltmp0:
	bl	__Znwm
Ltmp1:
; %bb.18:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x23, x0
	add	x8, x0, x22
	stp	w25, w20, [x8]
	mov	w9, #20                         ; =0x14
	madd	x28, x26, x9, x0
	mov	w9, #1                          ; =0x1
	stp	w9, w24, [x8, #8]
	add	x26, x8, #20
	str	w19, [x8, #16]
	mov	x1, x21
	mov	x2, x22
	bl	_memcpy
	str	x23, [sp, #592]
	str	x26, [sp, #600]
	str	x28, [sp, #608]
	cbz	x21, LBB0_20
; %bb.19:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x0, x21
	bl	__ZdlPv
	ldr	x28, [sp, #608]
LBB0_20:                                ;   in Loop: Header=BB0_13 Depth=4
	mov	x23, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x23, #3276, lsl #48
	mov	x10, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x10, #52429
	str	x26, [sp, #600]
	cmp	x26, x28
	b.lo	LBB0_12
LBB0_21:                                ;   in Loop: Header=BB0_13 Depth=4
	ldr	x21, [sp, #592]
	sub	x22, x26, x21
	asr	x8, x22, #2
	mov	x9, #1                          ; =0x1
	madd	x8, x8, x10, x9
	cmp	x8, x23
	b.hi	LBB0_34
; %bb.22:                               ;   in Loop: Header=BB0_13 Depth=4
	sub	x9, x28, x21
	asr	x9, x9, #2
	mul	x9, x9, x10
	lsl	x10, x9, #1
	cmp	x10, x8
	csel	x8, x10, x8, hi
	mov	x10, #7378697629483820646       ; =0x6666666666666666
	movk	x10, #1638, lsl #48
	cmp	x9, x10
	csel	x26, x8, x23, lo
	cmp	x26, x23
	b.hi	LBB0_35
; %bb.23:                               ;   in Loop: Header=BB0_13 Depth=4
	add	x8, x26, x26, lsl #2
	lsl	x0, x8, #2
Ltmp2:
	bl	__Znwm
Ltmp3:
; %bb.24:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x23, x0
	add	x8, x0, x22
	stp	w25, w20, [x8]
	mov	w9, #20                         ; =0x14
	madd	x26, x26, x9, x0
	mov	w9, #8                          ; =0x8
	stp	w9, w24, [x8, #8]
	add	x27, x8, #20
	str	w19, [x8, #16]
	mov	x1, x21
	mov	x2, x22
	bl	_memcpy
	str	x23, [sp, #592]
	str	x27, [sp, #600]
	str	x26, [sp, #608]
	cbz	x21, LBB0_26
; %bb.25:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x0, x21
	bl	__ZdlPv
LBB0_26:                                ;   in Loop: Header=BB0_13 Depth=4
	mov	x23, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x23, #3276, lsl #48
	mov	x10, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x10, #52429
	str	x27, [sp, #600]
	add	w20, w20, #1
	cmp	w20, #30
	b.ne	LBB0_13
	b	LBB0_10
LBB0_27:                                ;   in Loop: Header=BB0_7 Depth=1
	ldr	x8, [sp, #592]
	mov	w9, #20                         ; =0x14
	ldr	x11, [sp, #168]                 ; 8-byte Folded Reload
	smaddl	x19, w11, w9, x8
	sub	x8, x27, x19
	cmp	x8, #21
	b.lt	LBB0_6
; %bb.28:                               ;   in Loop: Header=BB0_7 Depth=1
	mov	x9, #-3689348814741910324       ; =0xcccccccccccccccc
	movk	x9, #52429
	ldr	q0, [sp, #144]                  ; 16-byte Folded Reload
	str	q0, [sp, #304]
	sub	x20, x27, #20
	cmp	x20, x19
	b.ls	LBB0_5
; %bb.29:                               ;   in Loop: Header=BB0_7 Depth=1
	umulh	x8, x8, x9
	lsr	x8, x8, #4
	sub	x21, x8, #1
	mov	x22, x19
	b	LBB0_31
LBB0_30:                                ;   in Loop: Header=BB0_31 Depth=2
	add	x22, x22, #20
	sub	x21, x21, #1
	add	x19, x19, #20
	cmp	x22, x20
	b.hs	LBB0_5
LBB0_31:                                ;   Parent Loop BB0_7 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	stp	xzr, x21, [sp, #240]
Ltmp10:
	add	x0, sp, #304
	add	x1, sp, #648
	add	x2, sp, #240
	bl	__ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
Ltmp11:
; %bb.32:                               ;   in Loop: Header=BB0_31 Depth=2
	cbz	x0, LBB0_30
; %bb.33:                               ;   in Loop: Header=BB0_31 Depth=2
	mov	w8, #20                         ; =0x14
	madd	x8, x0, x8, x19
	ldr	w9, [x22, #16]
	ldr	q0, [x22]
	ldr	w10, [x8, #16]
	ldr	q1, [x8]
	str	q1, [x22]
	str	w10, [x22, #16]
	str	q0, [x8]
	str	w9, [x8, #16]
	b	LBB0_30
LBB0_34:
Ltmp7:
	bl	__ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
Ltmp8:
	b	LBB0_79
LBB0_35:
Ltmp5:
	bl	__ZSt28__throw_bad_array_new_lengthB9nqe210106v
Ltmp6:
	b	LBB0_79
LBB0_36:
	ldr	x8, [sp, #600]
	ldr	x9, [sp, #592]
	subs	x8, x8, x9
	ldr	x26, [sp, #136]                 ; 8-byte Folded Reload
	add	x27, sp, #616
	b.eq	LBB0_42
; %bb.37:
	asr	x8, x8, #2
	mov	x9, #-3689348814741910324       ; =0xcccccccccccccccc
	movk	x9, #52429
	mul	x19, x8, x9
	mov	x8, #-6148914691236517206       ; =0xaaaaaaaaaaaaaaaa
	movk	x8, #43691
	movk	x8, #2730, lsl #48
	cmp	x19, x8
	b.hs	LBB0_78
; %bb.38:
	add	x8, x19, x19, lsl #1
	lsl	x21, x8, #3
Ltmp13:
	mov	x0, x21
	bl	__Znwm
Ltmp14:
; %bb.39:
	mov	x20, x0
	sub	x22, x21, #24
	mov	x8, #-6148914691236517206       ; =0xaaaaaaaaaaaaaaaa
	movk	x8, #43691
	umulh	x8, x22, x8
	lsr	x8, x8, #4
	mov	w9, #24                         ; =0x18
	msub	x24, x8, x9, x22
	sub	x1, x21, x24
	bl	_bzero
Ltmp15:
	mov	x0, x21
	bl	__Znwm
Ltmp16:
; %bb.40:
	mov	x23, x0
	mov	w8, #24                         ; =0x18
	madd	x8, x19, x8, x0
	str	x0, [sp, #568]
	str	x8, [sp, #584]
	sub	x8, x22, x24
	add	x22, x8, #24
	mov	x1, x22
	bl	_bzero
	add	x8, x23, x22
	str	x8, [sp, #576]
Ltmp18:
	mov	x0, x21
	bl	__Znwm
Ltmp19:
; %bb.41:
	mov	x21, x0
	mov	w8, #24                         ; =0x18
	madd	x8, x19, x8, x0
	str	x0, [sp, #544]
	str	x8, [sp, #560]
	mov	x1, x22
	bl	_bzero
	add	x8, x21, x22
	str	x8, [sp, #552]
	b	LBB0_43
LBB0_42:
	mov	x20, #0                         ; =0x0
	str	xzr, [sp, #576]
	str	xzr, [sp, #568]
	str	xzr, [sp, #584]
	str	xzr, [sp, #552]
	str	xzr, [sp, #544]
	str	xzr, [sp, #560]
LBB0_43:
Lloh8:
	adrp	x8, l___const.main.watchers@PAGE
Lloh9:
	add	x8, x8, l___const.main.watchers@PAGEOFF
	ldp	q0, q1, [x8, #192]
	stp	q0, q1, [sp, #496]
	ldr	q0, [x8, #224]
	str	q0, [sp, #528]
	ldp	q0, q1, [x8, #128]
	stp	q0, q1, [sp, #432]
	ldp	q1, q0, [x8, #160]
	stp	q1, q0, [sp, #464]
	ldp	q0, q1, [x8, #64]
	stp	q0, q1, [sp, #368]
	ldp	q1, q0, [x8, #96]
	stp	q1, q0, [sp, #400]
	ldp	q0, q1, [x8]
	stp	q0, q1, [sp, #304]
	ldp	q1, q0, [x8, #32]
	stp	q1, q0, [sp, #336]
Lloh10:
	adrp	x8, l___const.main.reply@PAGE
Lloh11:
	add	x8, x8, l___const.main.reply@PAGEOFF
	ldp	q0, q1, [x8]
	stp	q0, q1, [sp, #240]
	ldp	q0, q1, [x8, #32]
	stp	q0, q1, [sp, #272]
Ltmp24:
	mov	w0, #8                          ; =0x8
	bl	__Znwm
Ltmp25:
; %bb.44:
Ltmp27:
	mov	x21, x0
	bl	__ZNSt3__115__thread_structC1Ev
Ltmp28:
; %bb.45:
	str	x21, [sp, #192]
Ltmp30:
	mov	w0, #40                         ; =0x28
	bl	__Znwm
Ltmp31:
; %bb.46:
	mov	x3, x0
	str	xzr, [sp, #192]
	add	x8, sp, #592
	stp	x21, x8, [x0]
	add	x8, sp, #568
	add	x9, sp, #616
	stp	x8, x9, [x0, #16]
	add	x8, sp, #240
	str	x8, [x0, #32]
	stur	x0, [x29, #-104]
Ltmp33:
Lloh12:
	adrp	x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_1EEEEEPvS9_@PAGE
Lloh13:
	add	x2, x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_1EEEEEPvS9_@PAGEOFF
	add	x0, sp, #232
	mov	x1, #0                          ; =0x0
	bl	_pthread_create
Ltmp34:
; %bb.47:
	cbnz	w0, LBB0_76
; %bb.48:
Ltmp38:
	mov	w0, #8                          ; =0x8
	bl	__Znwm
Ltmp39:
; %bb.49:
Ltmp41:
	mov	x21, x0
	bl	__ZNSt3__115__thread_structC1Ev
Ltmp42:
; %bb.50:
	str	x21, [sp, #192]
Ltmp44:
	mov	w0, #40                         ; =0x28
	bl	__Znwm
Ltmp45:
; %bb.51:
	mov	x3, x0
	str	xzr, [sp, #192]
	add	x8, sp, #592
	stp	x21, x8, [x0]
	add	x8, sp, #544
	add	x9, sp, #616
	stp	x8, x9, [x0, #16]
	add	x8, sp, #304
	str	x8, [x0, #32]
	stur	x0, [x29, #-104]
Ltmp47:
Lloh14:
	adrp	x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_2EEEEEPvS9_@PAGE
Lloh15:
	add	x2, x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_2EEEEEPvS9_@PAGEOFF
	add	x0, sp, #224
	mov	x1, #0                          ; =0x0
	bl	_pthread_create
Ltmp48:
; %bb.52:
	cbnz	w0, LBB0_77
; %bb.53:
	ldr	x8, [sp, #600]
	ldr	x9, [sp, #592]
	cmp	x8, x9
	b.eq	LBB0_57
; %bb.54:
	mov	x21, #0                         ; =0x0
	mov	x19, #0                         ; =0x0
	mov	w23, #16                        ; =0x10
	mov	x24, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x24, #52429
	mov	x22, x20
Lloh16:
	adrp	x25, l___const.main.request@PAGE
Lloh17:
	add	x25, x25, l___const.main.request@PAGEOFF
LBB0_55:                                ; =>This Inner Loop Header: Depth=1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x22]
	ldr	x8, [sp, #592]
	ldrsw	x8, [x8, x23]
	ldr	x8, [x25, x8, lsl #3]
	ldp	q0, q1, [x27]
	stp	q0, q1, [sp, #192]
Ltmp52:
	add	x0, sp, #192
	mov	x1, x21
	mov	x2, x22
	blr	x8
Ltmp53:
; %bb.56:                               ;   in Loop: Header=BB0_55 Depth=1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	add	x19, x19, #1
	ldr	x9, [sp, #600]
	ldr	x10, [sp, #592]
	sub	x9, x9, x10
	asr	x9, x9, #2
	mul	x9, x9, x24
	str	w8, [x22, #4]
	add	x21, x21, #1280
	add	x22, x22, #24
	add	x23, x23, #20
	cmp	x19, x9
	b.lo	LBB0_55
LBB0_57:
Ltmp55:
	add	x0, sp, #232
	bl	__ZNSt3__16thread4joinEv
Ltmp56:
; %bb.58:
Ltmp57:
	add	x0, sp, #224
	bl	__ZNSt3__16thread4joinEv
Ltmp58:
; %bb.59:
	ldr	x8, [sp, #632]
	ldr	x8, [x8]
	ldr	x9, [sp, #600]
	ldr	x10, [sp, #592]
	sub	x9, x9, x10
	cmp	x8, x9, lsl #6
	b.ne	LBB0_74
; %bb.60:
	ldr	x9, [sp, #616]
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB0_74
; %bb.61:
	ldr	x9, [sp, #624]
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB0_74
; %bb.62:
Lloh18:
	adrp	x0, l_.str.3@PAGE
Lloh19:
	add	x0, x0, l_.str.3@PAGEOFF
	bl	_puts
	ldr	x9, [sp, #600]
	ldr	x8, [sp, #592]
	cmp	x9, x8
	b.eq	LBB0_65
; %bb.63:
	mov	x19, #0                         ; =0x0
	mov	x22, #0                         ; =0x0
	mov	x23, #0                         ; =0x0
Lloh20:
	adrp	x25, __ZL3ops@PAGE
Lloh21:
	add	x25, x25, __ZL3ops@PAGEOFF
	mov	w24, #6                         ; =0x6
Lloh22:
	adrp	x27, __ZL3lag@PAGE
Lloh23:
	add	x27, x27, __ZL3lag@PAGEOFF
	mov	x28, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x28, #52429
Lloh24:
	adrp	x21, l_.str.4@PAGE
Lloh25:
	add	x21, x21, l_.str.4@PAGEOFF
LBB0_64:                                ; =>This Inner Loop Header: Depth=1
	add	x8, x8, x19
	ldp	w10, w9, [x8]
	mov	w11, #43691                     ; =0xaaab
	movk	w11, #10922, lsl #16
	smull	x11, w9, w11
	lsr	x12, x11, #63
	lsr	x11, x11, #32
	add	w11, w11, w12
	ldr	x12, [x25, w11, sxtw #3]
	msub	w9, w11, w24, w9
	ldp	w11, w13, [x8, #8]
	lsl	w11, w11, #3
	add	x14, x20, x22
	ldr	d0, [x14, #16]
	ldr	w15, [x14, #8]
	scvtf	d1, w15, #10
	ldr	x15, [sp, #544]
	add	x15, x15, x22
	ldr	w16, [x15, #8]
	scvtf	d2, w16, #10
	ldr	x16, [sp, #568]
	add	x16, x16, x22
	ldr	w8, [x8, #16]
	ldp	w17, w14, [x14]
	ldp	w0, w16, [x16]
	ldp	w1, w15, [x15]
	stp	x1, x15, [sp, #112]
	stp	x0, x16, [sp, #96]
	stp	x17, x14, [sp, #80]
	stp	d1, d2, [sp, #64]
	str	d0, [sp, #56]
	stp	x13, x8, [sp, #40]
	str	x11, [sp, #32]
	stp	x26, x10, [sp]
	ldr	w8, [x27, w9, sxtw #2]
	stp	x12, x8, [sp, #16]
	mov	x0, x21
	bl	_printf
	add	x23, x23, #1
	ldr	x9, [sp, #600]
	ldr	x8, [sp, #592]
	sub	x9, x9, x8
	asr	x9, x9, #2
	mul	x9, x9, x28
	add	x22, x22, #24
	add	x19, x19, #20
	cmp	x23, x9
	b.lo	LBB0_64
LBB0_65:
	add	x0, sp, #224
	bl	__ZNSt3__16threadD1Ev
	add	x0, sp, #232
	bl	__ZNSt3__16threadD1Ev
	ldr	x0, [sp, #544]
	cbz	x0, LBB0_67
; %bb.66:
	str	x0, [sp, #552]
	bl	__ZdlPv
LBB0_67:
	ldr	x0, [sp, #568]
	cbz	x0, LBB0_69
; %bb.68:
	str	x0, [sp, #576]
	bl	__ZdlPv
LBB0_69:
	cbz	x20, LBB0_71
; %bb.70:
	mov	x0, x20
	bl	__ZdlPv
LBB0_71:
	ldr	x0, [sp, #592]
	cbz	x0, LBB0_73
; %bb.72:
	str	x0, [sp, #600]
	bl	__ZdlPv
LBB0_73:
	mov	w0, #0                          ; =0x0
	add	sp, sp, #3200
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #48]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #32]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #16]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp], #96             ; 16-byte Folded Reload
	ret
LBB0_74:
Ltmp59:
Lloh26:
	adrp	x0, l___func__.main@PAGE
Lloh27:
	add	x0, x0, l___func__.main@PAGEOFF
Lloh28:
	adrp	x1, l_.str@PAGE
Lloh29:
	add	x1, x1, l_.str@PAGEOFF
Lloh30:
	adrp	x3, l_.str.2@PAGE
Lloh31:
	add	x3, x3, l_.str.2@PAGEOFF
	mov	w2, #157                        ; =0x9d
	bl	___assert_rtn
Ltmp60:
	b	LBB0_79
LBB0_75:
	bl	_main.cold.1
LBB0_76:
Ltmp35:
Lloh32:
	adrp	x1, l_.str.14@PAGE
Lloh33:
	add	x1, x1, l_.str.14@PAGEOFF
	bl	__ZNSt3__120__throw_system_errorEiPKc
Ltmp36:
	b	LBB0_79
LBB0_77:
Ltmp49:
Lloh34:
	adrp	x1, l_.str.14@PAGE
Lloh35:
	add	x1, x1, l_.str.14@PAGEOFF
	bl	__ZNSt3__120__throw_system_errorEiPKc
Ltmp50:
	b	LBB0_79
LBB0_78:
Ltmp21:
	bl	__ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
Ltmp22:
LBB0_79:
	brk	#0x1
LBB0_80:
Ltmp20:
	b	LBB0_101
LBB0_81:
Ltmp17:
	b	LBB0_106
LBB0_82:
Ltmp23:
	ldr	x8, [sp, #592]
	cbz	x8, LBB0_104
	b	LBB0_109
LBB0_83:
Ltmp46:
	mov	x19, x0
	b	LBB0_90
LBB0_84:
Ltmp43:
	mov	x19, x0
	mov	x0, x21
	bl	__ZdlPv
	b	LBB0_97
LBB0_85:
Ltmp40:
	mov	x19, x0
	b	LBB0_97
LBB0_86:
Ltmp32:
	mov	x19, x0
	b	LBB0_92
LBB0_87:
Ltmp29:
	mov	x19, x0
	mov	x0, x21
	bl	__ZdlPv
	b	LBB0_98
LBB0_88:
Ltmp26:
	mov	x19, x0
	b	LBB0_98
LBB0_89:
Ltmp51:
	mov	x19, x0
	sub	x0, x29, #104
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev
LBB0_90:
	add	x0, sp, #192
	bl	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	b	LBB0_97
LBB0_91:
Ltmp37:
	mov	x19, x0
	sub	x0, x29, #104
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev
LBB0_92:
	add	x0, sp, #192
	bl	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	b	LBB0_98
LBB0_93:
Ltmp54:
	b	LBB0_96
LBB0_94:
Ltmp12:
	ldr	x8, [sp, #592]
	cbz	x8, LBB0_104
	b	LBB0_109
LBB0_95:
Ltmp61:
LBB0_96:
	mov	x19, x0
	add	x0, sp, #224
	bl	__ZNSt3__16threadD1Ev
LBB0_97:
	add	x0, sp, #232
	bl	__ZNSt3__16threadD1Ev
LBB0_98:
	ldr	x0, [sp, #544]
	cbz	x0, LBB0_100
; %bb.99:
	str	x0, [sp, #552]
	bl	__ZdlPv
LBB0_100:
	mov	x0, x19
LBB0_101:
	ldr	x8, [sp, #568]
	cbnz	x8, LBB0_105
; %bb.102:
	cbnz	x20, LBB0_106
LBB0_103:
	ldr	x8, [sp, #592]
	cbnz	x8, LBB0_109
LBB0_104:
	bl	__Unwind_Resume
LBB0_105:
	str	x8, [sp, #576]
	mov	x19, x0
	mov	x0, x8
	bl	__ZdlPv
	mov	x0, x19
	cbz	x20, LBB0_103
LBB0_106:
	mov	x19, x0
	mov	x0, x20
	bl	__ZdlPv
	mov	x0, x19
	ldr	x8, [sp, #592]
	cbz	x8, LBB0_104
	b	LBB0_109
LBB0_107:
Ltmp4:
	ldr	x8, [sp, #592]
	cbz	x8, LBB0_104
	b	LBB0_109
LBB0_108:
Ltmp9:
	ldr	x8, [sp, #592]
	cbz	x8, LBB0_104
LBB0_109:
	str	x8, [sp, #600]
	mov	x19, x0
	mov	x0, x8
	bl	__ZdlPv
	mov	x0, x19
	bl	__Unwind_Resume
	.loh AdrpAdd	Lloh0, Lloh1
	.loh AdrpLdr	Lloh2, Lloh3
	.loh AdrpAdd	Lloh4, Lloh5
	.loh AdrpAdd	Lloh6, Lloh7
	.loh AdrpAdd	Lloh10, Lloh11
	.loh AdrpAdd	Lloh8, Lloh9
	.loh AdrpAdd	Lloh12, Lloh13
	.loh AdrpAdd	Lloh14, Lloh15
	.loh AdrpAdd	Lloh16, Lloh17
	.loh AdrpAdd	Lloh18, Lloh19
	.loh AdrpAdd	Lloh24, Lloh25
	.loh AdrpAdd	Lloh22, Lloh23
	.loh AdrpAdd	Lloh20, Lloh21
	.loh AdrpAdd	Lloh30, Lloh31
	.loh AdrpAdd	Lloh28, Lloh29
	.loh AdrpAdd	Lloh26, Lloh27
	.loh AdrpAdd	Lloh32, Lloh33
	.loh AdrpAdd	Lloh34, Lloh35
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
	.uleb128 Ltmp0-Lfunc_begin0             ; >> Call Site 1 <<
	.uleb128 Ltmp1-Ltmp0                    ;   Call between Ltmp0 and Ltmp1
	.uleb128 Ltmp4-Lfunc_begin0             ;     jumps to Ltmp4
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp1-Lfunc_begin0             ; >> Call Site 2 <<
	.uleb128 Ltmp2-Ltmp1                    ;   Call between Ltmp1 and Ltmp2
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp2-Lfunc_begin0             ; >> Call Site 3 <<
	.uleb128 Ltmp3-Ltmp2                    ;   Call between Ltmp2 and Ltmp3
	.uleb128 Ltmp4-Lfunc_begin0             ;     jumps to Ltmp4
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp3-Lfunc_begin0             ; >> Call Site 4 <<
	.uleb128 Ltmp10-Ltmp3                   ;   Call between Ltmp3 and Ltmp10
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp10-Lfunc_begin0            ; >> Call Site 5 <<
	.uleb128 Ltmp11-Ltmp10                  ;   Call between Ltmp10 and Ltmp11
	.uleb128 Ltmp12-Lfunc_begin0            ;     jumps to Ltmp12
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp7-Lfunc_begin0             ; >> Call Site 6 <<
	.uleb128 Ltmp6-Ltmp7                    ;   Call between Ltmp7 and Ltmp6
	.uleb128 Ltmp9-Lfunc_begin0             ;     jumps to Ltmp9
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp13-Lfunc_begin0            ; >> Call Site 7 <<
	.uleb128 Ltmp14-Ltmp13                  ;   Call between Ltmp13 and Ltmp14
	.uleb128 Ltmp23-Lfunc_begin0            ;     jumps to Ltmp23
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp14-Lfunc_begin0            ; >> Call Site 8 <<
	.uleb128 Ltmp15-Ltmp14                  ;   Call between Ltmp14 and Ltmp15
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp15-Lfunc_begin0            ; >> Call Site 9 <<
	.uleb128 Ltmp16-Ltmp15                  ;   Call between Ltmp15 and Ltmp16
	.uleb128 Ltmp17-Lfunc_begin0            ;     jumps to Ltmp17
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp16-Lfunc_begin0            ; >> Call Site 10 <<
	.uleb128 Ltmp18-Ltmp16                  ;   Call between Ltmp16 and Ltmp18
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp18-Lfunc_begin0            ; >> Call Site 11 <<
	.uleb128 Ltmp19-Ltmp18                  ;   Call between Ltmp18 and Ltmp19
	.uleb128 Ltmp20-Lfunc_begin0            ;     jumps to Ltmp20
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp19-Lfunc_begin0            ; >> Call Site 12 <<
	.uleb128 Ltmp24-Ltmp19                  ;   Call between Ltmp19 and Ltmp24
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp24-Lfunc_begin0            ; >> Call Site 13 <<
	.uleb128 Ltmp25-Ltmp24                  ;   Call between Ltmp24 and Ltmp25
	.uleb128 Ltmp26-Lfunc_begin0            ;     jumps to Ltmp26
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp27-Lfunc_begin0            ; >> Call Site 14 <<
	.uleb128 Ltmp28-Ltmp27                  ;   Call between Ltmp27 and Ltmp28
	.uleb128 Ltmp29-Lfunc_begin0            ;     jumps to Ltmp29
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp30-Lfunc_begin0            ; >> Call Site 15 <<
	.uleb128 Ltmp31-Ltmp30                  ;   Call between Ltmp30 and Ltmp31
	.uleb128 Ltmp32-Lfunc_begin0            ;     jumps to Ltmp32
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp33-Lfunc_begin0            ; >> Call Site 16 <<
	.uleb128 Ltmp34-Ltmp33                  ;   Call between Ltmp33 and Ltmp34
	.uleb128 Ltmp37-Lfunc_begin0            ;     jumps to Ltmp37
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp38-Lfunc_begin0            ; >> Call Site 17 <<
	.uleb128 Ltmp39-Ltmp38                  ;   Call between Ltmp38 and Ltmp39
	.uleb128 Ltmp40-Lfunc_begin0            ;     jumps to Ltmp40
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp41-Lfunc_begin0            ; >> Call Site 18 <<
	.uleb128 Ltmp42-Ltmp41                  ;   Call between Ltmp41 and Ltmp42
	.uleb128 Ltmp43-Lfunc_begin0            ;     jumps to Ltmp43
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp44-Lfunc_begin0            ; >> Call Site 19 <<
	.uleb128 Ltmp45-Ltmp44                  ;   Call between Ltmp44 and Ltmp45
	.uleb128 Ltmp46-Lfunc_begin0            ;     jumps to Ltmp46
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp47-Lfunc_begin0            ; >> Call Site 20 <<
	.uleb128 Ltmp48-Ltmp47                  ;   Call between Ltmp47 and Ltmp48
	.uleb128 Ltmp51-Lfunc_begin0            ;     jumps to Ltmp51
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp52-Lfunc_begin0            ; >> Call Site 21 <<
	.uleb128 Ltmp53-Ltmp52                  ;   Call between Ltmp52 and Ltmp53
	.uleb128 Ltmp54-Lfunc_begin0            ;     jumps to Ltmp54
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp55-Lfunc_begin0            ; >> Call Site 22 <<
	.uleb128 Ltmp60-Ltmp55                  ;   Call between Ltmp55 and Ltmp60
	.uleb128 Ltmp61-Lfunc_begin0            ;     jumps to Ltmp61
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp60-Lfunc_begin0            ; >> Call Site 23 <<
	.uleb128 Ltmp35-Ltmp60                  ;   Call between Ltmp60 and Ltmp35
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp35-Lfunc_begin0            ; >> Call Site 24 <<
	.uleb128 Ltmp36-Ltmp35                  ;   Call between Ltmp35 and Ltmp36
	.uleb128 Ltmp37-Lfunc_begin0            ;     jumps to Ltmp37
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp49-Lfunc_begin0            ; >> Call Site 25 <<
	.uleb128 Ltmp50-Ltmp49                  ;   Call between Ltmp49 and Ltmp50
	.uleb128 Ltmp51-Lfunc_begin0            ;     jumps to Ltmp51
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp21-Lfunc_begin0            ; >> Call Site 26 <<
	.uleb128 Ltmp22-Ltmp21                  ;   Call between Ltmp21 and Ltmp22
	.uleb128 Ltmp23-Lfunc_begin0            ;     jumps to Ltmp23
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp22-Lfunc_begin0            ; >> Call Site 27 <<
	.uleb128 Lfunc_end0-Ltmp22              ;   Call between Ltmp22 and Lfunc_end0
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
Lcst_end0:
	.p2align	2, 0x0
                                        ; -- End function
	.section	__TEXT,__text,regular,pure_instructions
	.globl	__Z8observerILi0ELi0EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi0ELi0EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi0ELi0EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi0ELi0EEyPyS0_yyR3Log:    ; @_Z8observerILi0ELi0EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB1_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, x3
LBB1_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x11
	b.eq	LBB1_2
; %bb.3:                                ;   in Loop: Header=BB1_2 Depth=1
	cmp	x3, x9
	b.hi	LBB1_5
; %bb.4:                                ;   in Loop: Header=BB1_2 Depth=1
	mov	x11, x1
	; InlineAsm Start
	eor	x11, x11, x3
	eor	x11, x11, x3
	; InlineAsm End
	; InlineAsm Start
	nop
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x11, x3
	cmp	x3, x9
	b.lo	LBB1_2
LBB1_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB1_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi5ELi0EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi5ELi0EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi5ELi0EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi5ELi0EEyPyS0_yyR3Log:    ; @_Z8observerILi5ELi0EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB2_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB2_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB2_2
; %bb.3:                                ;   in Loop: Header=BB2_2 Depth=1
	cmp	x3, x9
	b.hi	LBB2_5
; %bb.4:                                ;   in Loop: Header=BB2_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	nop
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB2_2
LBB2_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB2_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi10ELi0EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi10ELi0EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi10ELi0EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi10ELi0EEyPyS0_yyR3Log:   ; @_Z8observerILi10ELi0EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB3_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB3_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB3_2
; %bb.3:                                ;   in Loop: Header=BB3_2 Depth=1
	cmp	x3, x9
	b.hi	LBB3_5
; %bb.4:                                ;   in Loop: Header=BB3_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	nop
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB3_2
LBB3_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB3_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi48ELi0EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi48ELi0EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi48ELi0EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi48ELi0EEyPyS0_yyR3Log:   ; @_Z8observerILi48ELi0EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB4_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB4_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB4_2
; %bb.3:                                ;   in Loop: Header=BB4_2 Depth=1
	cmp	x3, x9
	b.hi	LBB4_5
; %bb.4:                                ;   in Loop: Header=BB4_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	nop
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB4_2
LBB4_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB4_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi64ELi0EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi64ELi0EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi64ELi0EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi64ELi0EEyPyS0_yyR3Log:   ; @_Z8observerILi64ELi0EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB5_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB5_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB5_2
; %bb.3:                                ;   in Loop: Header=BB5_2 Depth=1
	cmp	x3, x9
	b.hi	LBB5_5
; %bb.4:                                ;   in Loop: Header=BB5_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	nop
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB5_2
LBB5_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB5_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi80ELi0EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi80ELi0EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi80ELi0EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi80ELi0EEyPyS0_yyR3Log:   ; @_Z8observerILi80ELi0EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB6_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB6_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB6_2
; %bb.3:                                ;   in Loop: Header=BB6_2 Depth=1
	cmp	x3, x9
	b.hi	LBB6_5
; %bb.4:                                ;   in Loop: Header=BB6_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	nop
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB6_2
LBB6_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB6_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi0ELi1EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi0ELi1EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi0ELi1EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi0ELi1EEyPyS0_yyR3Log:    ; @_Z8observerILi0ELi1EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	add	x10, x2, #1280
	cmp	x3, x10
	b.hs	LBB7_7
; %bb.1:
	mov	x9, #0                          ; =0x0
	mov	w8, #0                          ; =0x0
	add	x11, x2, #256
	mov	x12, x3
LBB7_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB7_2
; %bb.3:                                ;   in Loop: Header=BB7_2 Depth=1
	cmp	x3, x10
	b.hi	LBB7_5
; %bb.4:                                ;   in Loop: Header=BB7_2 Depth=1
	mov	x12, x1
	; InlineAsm Start
	eor	x12, x12, x3
	eor	x12, x12, x3
	; InlineAsm End
	; InlineAsm Start
	ldr	x12, [x12]
	; InlineAsm End
	orr	x9, x12, x9
	cmp	x3, x11
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x10
	b.lo	LBB7_2
LBB7_5:
	cbnz	x9, LBB7_8
; %bb.6:
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB7_7:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB7_8:
Lloh36:
	adrp	x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGE
Lloh37:
	add	x0, x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGEOFF
Lloh38:
	adrp	x1, l_.str@PAGE
Lloh39:
	add	x1, x1, l_.str@PAGEOFF
Lloh40:
	adrp	x3, l_.str.11@PAGE
Lloh41:
	add	x3, x3, l_.str.11@PAGEOFF
	mov	w2, #70                         ; =0x46
	bl	___assert_rtn
	.loh AdrpAdd	Lloh40, Lloh41
	.loh AdrpAdd	Lloh38, Lloh39
	.loh AdrpAdd	Lloh36, Lloh37
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi5ELi1EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi5ELi1EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi5ELi1EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi5ELi1EEyPyS0_yyR3Log:    ; @_Z8observerILi5ELi1EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	add	x10, x2, #1280
	cmp	x3, x10
	b.hs	LBB8_7
; %bb.1:
	mov	x9, #0                          ; =0x0
	mov	w8, #0                          ; =0x0
	add	x11, x2, #256
	mov	x12, #1                         ; =0x1
	movk	x12, #8192, lsl #48
	mov	x13, x3
LBB8_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x13
	b.eq	LBB8_2
; %bb.3:                                ;   in Loop: Header=BB8_2 Depth=1
	cmp	x3, x10
	b.hi	LBB8_5
; %bb.4:                                ;   in Loop: Header=BB8_2 Depth=1
	mov	x13, x3
	; InlineAsm Start
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	; InlineAsm End
	mov	x14, x1
	; InlineAsm Start
	eor	x14, x14, x13
	eor	x14, x14, x13
	; InlineAsm End
	; InlineAsm Start
	ldr	x13, [x14]
	; InlineAsm End
	orr	x9, x13, x9
	cmp	x3, x11
	cinc	w8, w8, hi
	mov	x13, x3
	cmp	x3, x10
	b.lo	LBB8_2
LBB8_5:
	cbnz	x9, LBB8_8
; %bb.6:
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB8_7:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB8_8:
Lloh42:
	adrp	x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGE
Lloh43:
	add	x0, x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGEOFF
Lloh44:
	adrp	x1, l_.str@PAGE
Lloh45:
	add	x1, x1, l_.str@PAGEOFF
Lloh46:
	adrp	x3, l_.str.11@PAGE
Lloh47:
	add	x3, x3, l_.str.11@PAGEOFF
	mov	w2, #70                         ; =0x46
	bl	___assert_rtn
	.loh AdrpAdd	Lloh46, Lloh47
	.loh AdrpAdd	Lloh44, Lloh45
	.loh AdrpAdd	Lloh42, Lloh43
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi10ELi1EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi10ELi1EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi10ELi1EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi10ELi1EEyPyS0_yyR3Log:   ; @_Z8observerILi10ELi1EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	add	x10, x2, #1280
	cmp	x3, x10
	b.hs	LBB9_7
; %bb.1:
	mov	x9, #0                          ; =0x0
	mov	w8, #0                          ; =0x0
	add	x11, x2, #256
	mov	x12, #1                         ; =0x1
	movk	x12, #8192, lsl #48
	mov	x13, x3
LBB9_2:                                 ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x13
	b.eq	LBB9_2
; %bb.3:                                ;   in Loop: Header=BB9_2 Depth=1
	cmp	x3, x10
	b.hi	LBB9_5
; %bb.4:                                ;   in Loop: Header=BB9_2 Depth=1
	mov	x13, x3
	; InlineAsm Start
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	; InlineAsm End
	mov	x14, x1
	; InlineAsm Start
	eor	x14, x14, x13
	eor	x14, x14, x13
	; InlineAsm End
	; InlineAsm Start
	ldr	x13, [x14]
	; InlineAsm End
	orr	x9, x13, x9
	cmp	x3, x11
	cinc	w8, w8, hi
	mov	x13, x3
	cmp	x3, x10
	b.lo	LBB9_2
LBB9_5:
	cbnz	x9, LBB9_8
; %bb.6:
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB9_7:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB9_8:
Lloh48:
	adrp	x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGE
Lloh49:
	add	x0, x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGEOFF
Lloh50:
	adrp	x1, l_.str@PAGE
Lloh51:
	add	x1, x1, l_.str@PAGEOFF
Lloh52:
	adrp	x3, l_.str.11@PAGE
Lloh53:
	add	x3, x3, l_.str.11@PAGEOFF
	mov	w2, #70                         ; =0x46
	bl	___assert_rtn
	.loh AdrpAdd	Lloh52, Lloh53
	.loh AdrpAdd	Lloh50, Lloh51
	.loh AdrpAdd	Lloh48, Lloh49
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi48ELi1EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi48ELi1EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi48ELi1EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi48ELi1EEyPyS0_yyR3Log:   ; @_Z8observerILi48ELi1EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	add	x10, x2, #1280
	cmp	x3, x10
	b.hs	LBB10_7
; %bb.1:
	mov	x9, #0                          ; =0x0
	mov	w8, #0                          ; =0x0
	add	x11, x2, #256
	mov	x12, #1                         ; =0x1
	movk	x12, #8192, lsl #48
	mov	x13, x3
LBB10_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x13
	b.eq	LBB10_2
; %bb.3:                                ;   in Loop: Header=BB10_2 Depth=1
	cmp	x3, x10
	b.hi	LBB10_5
; %bb.4:                                ;   in Loop: Header=BB10_2 Depth=1
	mov	x13, x3
	; InlineAsm Start
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	; InlineAsm End
	mov	x14, x1
	; InlineAsm Start
	eor	x14, x14, x13
	eor	x14, x14, x13
	; InlineAsm End
	; InlineAsm Start
	ldr	x13, [x14]
	; InlineAsm End
	orr	x9, x13, x9
	cmp	x3, x11
	cinc	w8, w8, hi
	mov	x13, x3
	cmp	x3, x10
	b.lo	LBB10_2
LBB10_5:
	cbnz	x9, LBB10_8
; %bb.6:
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB10_7:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB10_8:
Lloh54:
	adrp	x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGE
Lloh55:
	add	x0, x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGEOFF
Lloh56:
	adrp	x1, l_.str@PAGE
Lloh57:
	add	x1, x1, l_.str@PAGEOFF
Lloh58:
	adrp	x3, l_.str.11@PAGE
Lloh59:
	add	x3, x3, l_.str.11@PAGEOFF
	mov	w2, #70                         ; =0x46
	bl	___assert_rtn
	.loh AdrpAdd	Lloh58, Lloh59
	.loh AdrpAdd	Lloh56, Lloh57
	.loh AdrpAdd	Lloh54, Lloh55
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi64ELi1EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi64ELi1EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi64ELi1EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi64ELi1EEyPyS0_yyR3Log:   ; @_Z8observerILi64ELi1EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	add	x10, x2, #1280
	cmp	x3, x10
	b.hs	LBB11_7
; %bb.1:
	mov	x9, #0                          ; =0x0
	mov	w8, #0                          ; =0x0
	add	x11, x2, #256
	mov	x12, #1                         ; =0x1
	movk	x12, #8192, lsl #48
	mov	x13, x3
LBB11_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x13
	b.eq	LBB11_2
; %bb.3:                                ;   in Loop: Header=BB11_2 Depth=1
	cmp	x3, x10
	b.hi	LBB11_5
; %bb.4:                                ;   in Loop: Header=BB11_2 Depth=1
	mov	x13, x3
	; InlineAsm Start
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	; InlineAsm End
	mov	x14, x1
	; InlineAsm Start
	eor	x14, x14, x13
	eor	x14, x14, x13
	; InlineAsm End
	; InlineAsm Start
	ldr	x13, [x14]
	; InlineAsm End
	orr	x9, x13, x9
	cmp	x3, x11
	cinc	w8, w8, hi
	mov	x13, x3
	cmp	x3, x10
	b.lo	LBB11_2
LBB11_5:
	cbnz	x9, LBB11_8
; %bb.6:
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB11_7:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB11_8:
Lloh60:
	adrp	x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGE
Lloh61:
	add	x0, x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGEOFF
Lloh62:
	adrp	x1, l_.str@PAGE
Lloh63:
	add	x1, x1, l_.str@PAGEOFF
Lloh64:
	adrp	x3, l_.str.11@PAGE
Lloh65:
	add	x3, x3, l_.str.11@PAGEOFF
	mov	w2, #70                         ; =0x46
	bl	___assert_rtn
	.loh AdrpAdd	Lloh64, Lloh65
	.loh AdrpAdd	Lloh62, Lloh63
	.loh AdrpAdd	Lloh60, Lloh61
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi80ELi1EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi80ELi1EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi80ELi1EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi80ELi1EEyPyS0_yyR3Log:   ; @_Z8observerILi80ELi1EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	add	x10, x2, #1280
	cmp	x3, x10
	b.hs	LBB12_7
; %bb.1:
	mov	x9, #0                          ; =0x0
	mov	w8, #0                          ; =0x0
	add	x11, x2, #256
	mov	x12, #1                         ; =0x1
	movk	x12, #8192, lsl #48
	mov	x13, x3
LBB12_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x13
	b.eq	LBB12_2
; %bb.3:                                ;   in Loop: Header=BB12_2 Depth=1
	cmp	x3, x10
	b.hi	LBB12_5
; %bb.4:                                ;   in Loop: Header=BB12_2 Depth=1
	mov	x13, x3
	; InlineAsm Start
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	mul	x13, x13, x12
	; InlineAsm End
	mov	x14, x1
	; InlineAsm Start
	eor	x14, x14, x13
	eor	x14, x14, x13
	; InlineAsm End
	; InlineAsm Start
	ldr	x13, [x14]
	; InlineAsm End
	orr	x9, x13, x9
	cmp	x3, x11
	cinc	w8, w8, hi
	mov	x13, x3
	cmp	x3, x10
	b.lo	LBB12_2
LBB12_5:
	cbnz	x9, LBB12_8
; %bb.6:
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB12_7:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
LBB12_8:
Lloh66:
	adrp	x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGE
Lloh67:
	add	x0, x0, l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log@PAGEOFF
Lloh68:
	adrp	x1, l_.str@PAGE
Lloh69:
	add	x1, x1, l_.str@PAGEOFF
Lloh70:
	adrp	x3, l_.str.11@PAGE
Lloh71:
	add	x3, x3, l_.str.11@PAGEOFF
	mov	w2, #70                         ; =0x46
	bl	___assert_rtn
	.loh AdrpAdd	Lloh70, Lloh71
	.loh AdrpAdd	Lloh68, Lloh69
	.loh AdrpAdd	Lloh66, Lloh67
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi0ELi2EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi0ELi2EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi0ELi2EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi0ELi2EEyPyS0_yyR3Log:    ; @_Z8observerILi0ELi2EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB13_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, x3
LBB13_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x11
	b.eq	LBB13_2
; %bb.3:                                ;   in Loop: Header=BB13_2 Depth=1
	cmp	x3, x9
	b.hi	LBB13_5
; %bb.4:                                ;   in Loop: Header=BB13_2 Depth=1
	mov	x11, x1
	; InlineAsm Start
	eor	x11, x11, x3
	eor	x11, x11, x3
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl1keep, [x11]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x11, x3
	cmp	x3, x9
	b.lo	LBB13_2
LBB13_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB13_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi5ELi2EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi5ELi2EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi5ELi2EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi5ELi2EEyPyS0_yyR3Log:    ; @_Z8observerILi5ELi2EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB14_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB14_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB14_2
; %bb.3:                                ;   in Loop: Header=BB14_2 Depth=1
	cmp	x3, x9
	b.hi	LBB14_5
; %bb.4:                                ;   in Loop: Header=BB14_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB14_2
LBB14_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB14_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi10ELi2EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi10ELi2EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi10ELi2EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi10ELi2EEyPyS0_yyR3Log:   ; @_Z8observerILi10ELi2EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB15_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB15_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB15_2
; %bb.3:                                ;   in Loop: Header=BB15_2 Depth=1
	cmp	x3, x9
	b.hi	LBB15_5
; %bb.4:                                ;   in Loop: Header=BB15_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB15_2
LBB15_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB15_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi48ELi2EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi48ELi2EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi48ELi2EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi48ELi2EEyPyS0_yyR3Log:   ; @_Z8observerILi48ELi2EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB16_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB16_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB16_2
; %bb.3:                                ;   in Loop: Header=BB16_2 Depth=1
	cmp	x3, x9
	b.hi	LBB16_5
; %bb.4:                                ;   in Loop: Header=BB16_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB16_2
LBB16_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB16_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi64ELi2EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi64ELi2EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi64ELi2EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi64ELi2EEyPyS0_yyR3Log:   ; @_Z8observerILi64ELi2EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB17_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB17_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB17_2
; %bb.3:                                ;   in Loop: Header=BB17_2 Depth=1
	cmp	x3, x9
	b.hi	LBB17_5
; %bb.4:                                ;   in Loop: Header=BB17_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB17_2
LBB17_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB17_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi80ELi2EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi80ELi2EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi80ELi2EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi80ELi2EEyPyS0_yyR3Log:   ; @_Z8observerILi80ELi2EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB18_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB18_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB18_2
; %bb.3:                                ;   in Loop: Header=BB18_2 Depth=1
	cmp	x3, x9
	b.hi	LBB18_5
; %bb.4:                                ;   in Loop: Header=BB18_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB18_2
LBB18_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB18_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi0ELi3EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi0ELi3EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi0ELi3EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi0ELi3EEyPyS0_yyR3Log:    ; @_Z8observerILi0ELi3EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB19_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, x3
LBB19_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x11
	b.eq	LBB19_2
; %bb.3:                                ;   in Loop: Header=BB19_2 Depth=1
	cmp	x3, x9
	b.hi	LBB19_5
; %bb.4:                                ;   in Loop: Header=BB19_2 Depth=1
	mov	x11, x1
	; InlineAsm Start
	eor	x11, x11, x3
	eor	x11, x11, x3
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl2keep, [x11]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x11, x3
	cmp	x3, x9
	b.lo	LBB19_2
LBB19_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB19_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi5ELi3EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi5ELi3EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi5ELi3EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi5ELi3EEyPyS0_yyR3Log:    ; @_Z8observerILi5ELi3EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB20_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB20_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB20_2
; %bb.3:                                ;   in Loop: Header=BB20_2 Depth=1
	cmp	x3, x9
	b.hi	LBB20_5
; %bb.4:                                ;   in Loop: Header=BB20_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl2keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB20_2
LBB20_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB20_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi10ELi3EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi10ELi3EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi10ELi3EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi10ELi3EEyPyS0_yyR3Log:   ; @_Z8observerILi10ELi3EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB21_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB21_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB21_2
; %bb.3:                                ;   in Loop: Header=BB21_2 Depth=1
	cmp	x3, x9
	b.hi	LBB21_5
; %bb.4:                                ;   in Loop: Header=BB21_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl2keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB21_2
LBB21_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB21_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi48ELi3EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi48ELi3EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi48ELi3EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi48ELi3EEyPyS0_yyR3Log:   ; @_Z8observerILi48ELi3EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB22_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB22_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB22_2
; %bb.3:                                ;   in Loop: Header=BB22_2 Depth=1
	cmp	x3, x9
	b.hi	LBB22_5
; %bb.4:                                ;   in Loop: Header=BB22_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl2keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB22_2
LBB22_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB22_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi64ELi3EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi64ELi3EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi64ELi3EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi64ELi3EEyPyS0_yyR3Log:   ; @_Z8observerILi64ELi3EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB23_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB23_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB23_2
; %bb.3:                                ;   in Loop: Header=BB23_2 Depth=1
	cmp	x3, x9
	b.hi	LBB23_5
; %bb.4:                                ;   in Loop: Header=BB23_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl2keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB23_2
LBB23_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB23_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi80ELi3EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi80ELi3EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi80ELi3EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi80ELi3EEyPyS0_yyR3Log:   ; @_Z8observerILi80ELi3EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB24_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB24_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB24_2
; %bb.3:                                ;   in Loop: Header=BB24_2 Depth=1
	cmp	x3, x9
	b.hi	LBB24_5
; %bb.4:                                ;   in Loop: Header=BB24_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pldl2keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB24_2
LBB24_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB24_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi0ELi4EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi0ELi4EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi0ELi4EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi0ELi4EEyPyS0_yyR3Log:    ; @_Z8observerILi0ELi4EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB25_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, x3
LBB25_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x11
	b.eq	LBB25_2
; %bb.3:                                ;   in Loop: Header=BB25_2 Depth=1
	cmp	x3, x9
	b.hi	LBB25_5
; %bb.4:                                ;   in Loop: Header=BB25_2 Depth=1
	mov	x11, x1
	; InlineAsm Start
	eor	x11, x11, x3
	eor	x11, x11, x3
	; InlineAsm End
	; InlineAsm Start
	prfm	pstl1keep, [x11]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x11, x3
	cmp	x3, x9
	b.lo	LBB25_2
LBB25_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB25_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi5ELi4EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi5ELi4EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi5ELi4EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi5ELi4EEyPyS0_yyR3Log:    ; @_Z8observerILi5ELi4EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB26_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB26_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB26_2
; %bb.3:                                ;   in Loop: Header=BB26_2 Depth=1
	cmp	x3, x9
	b.hi	LBB26_5
; %bb.4:                                ;   in Loop: Header=BB26_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pstl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB26_2
LBB26_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB26_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi10ELi4EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi10ELi4EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi10ELi4EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi10ELi4EEyPyS0_yyR3Log:   ; @_Z8observerILi10ELi4EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB27_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB27_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB27_2
; %bb.3:                                ;   in Loop: Header=BB27_2 Depth=1
	cmp	x3, x9
	b.hi	LBB27_5
; %bb.4:                                ;   in Loop: Header=BB27_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pstl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB27_2
LBB27_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB27_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi48ELi4EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi48ELi4EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi48ELi4EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi48ELi4EEyPyS0_yyR3Log:   ; @_Z8observerILi48ELi4EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB28_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB28_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB28_2
; %bb.3:                                ;   in Loop: Header=BB28_2 Depth=1
	cmp	x3, x9
	b.hi	LBB28_5
; %bb.4:                                ;   in Loop: Header=BB28_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pstl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB28_2
LBB28_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB28_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi64ELi4EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi64ELi4EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi64ELi4EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi64ELi4EEyPyS0_yyR3Log:   ; @_Z8observerILi64ELi4EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB29_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB29_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB29_2
; %bb.3:                                ;   in Loop: Header=BB29_2 Depth=1
	cmp	x3, x9
	b.hi	LBB29_5
; %bb.4:                                ;   in Loop: Header=BB29_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pstl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB29_2
LBB29_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB29_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z8observerILi80ELi4EEyPyS0_yyR3Log ; -- Begin function _Z8observerILi80ELi4EEyPyS0_yyR3Log
	.weak_definition	__Z8observerILi80ELi4EEyPyS0_yyR3Log
	.p2align	2
__Z8observerILi80ELi4EEyPyS0_yyR3Log:   ; @_Z8observerILi80ELi4EEyPyS0_yyR3Log
	.cfi_startproc
; %bb.0:
	add	x9, x2, #1280
	cmp	x3, x9
	b.hs	LBB30_6
; %bb.1:
	mov	w8, #0                          ; =0x0
	add	x10, x2, #256
	mov	x11, #1                         ; =0x1
	movk	x11, #8192, lsl #48
	mov	x12, x3
LBB30_2:                                ; =>This Inner Loop Header: Depth=1
	ldapr	x3, [x0]
	cmp	x3, x12
	b.eq	LBB30_2
; %bb.3:                                ;   in Loop: Header=BB30_2 Depth=1
	cmp	x3, x9
	b.hi	LBB30_5
; %bb.4:                                ;   in Loop: Header=BB30_2 Depth=1
	mov	x12, x3
	; InlineAsm Start
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	mul	x12, x12, x11
	; InlineAsm End
	mov	x13, x1
	; InlineAsm Start
	eor	x13, x13, x12
	eor	x13, x13, x12
	; InlineAsm End
	; InlineAsm Start
	prfm	pstl1keep, [x13]
	; InlineAsm End
	cmp	x3, x10
	cinc	w8, w8, hi
	mov	x12, x3
	cmp	x3, x9
	b.lo	LBB30_2
LBB30_5:
	str	w8, [x4, #8]
	mov	x0, x3
	ret
LBB30_6:
	mov	w8, #0                          ; =0x0
	str	w8, [x4, #8]
	mov	x0, x3
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi0ELb0EEv5Linesy    ; -- Begin function _Z6workerILi0ELb0EEv5Linesy
	.weak_definition	__Z6workerILi0ELb0EEv5Linesy
	.p2align	2
__Z6workerILi0ELb0EEv5Linesy:           ; @_Z6workerILi0ELb0EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
LBB31_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB31_2 Depth 2
	add	x9, x1, x8
LBB31_2:                                ;   Parent Loop BB31_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x10, [x0]
	ldapr	x10, [x10]
	cmp	x10, x9
	b.ne	LBB31_2
; %bb.3:                                ;   in Loop: Header=BB31_1 Depth=1
	; InlineAsm Start
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	sub	x9, x9, #648
	; InlineAsm End
	ldr	x10, [x0, #16]
	stlr	x9, [x10]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB31_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi0ELb1EEv5Linesy    ; -- Begin function _Z6workerILi0ELb1EEv5Linesy
	.weak_definition	__Z6workerILi0ELb1EEv5Linesy
	.p2align	2
__Z6workerILi0ELb1EEv5Linesy:           ; @_Z6workerILi0ELb1EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
LBB32_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB32_2 Depth 2
	add	x9, x1, x8
LBB32_2:                                ;   Parent Loop BB32_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x10, [x0]
	ldapr	x10, [x10]
	cmp	x10, x9
	b.ne	LBB32_2
; %bb.3:                                ;   in Loop: Header=BB32_1 Depth=1
	mov	x10, x9
	; InlineAsm Start
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	sub	x10, x10, #648
	; InlineAsm End
	ldr	x11, [x0, #16]
	stlr	x10, [x11]
	ldr	x10, [x0, #24]
	stlr	x9, [x10]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB32_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi1ELb0EEv5Linesy    ; -- Begin function _Z6workerILi1ELb0EEv5Linesy
	.weak_definition	__Z6workerILi1ELb0EEv5Linesy
	.p2align	2
__Z6workerILi1ELb0EEv5Linesy:           ; @_Z6workerILi1ELb0EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
	mov	x9, #1                          ; =0x1
	movk	x9, #8192, lsl #48
LBB33_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB33_2 Depth 2
	add	x10, x1, x8
LBB33_2:                                ;   Parent Loop BB33_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x11, [x0]
	ldapr	x11, [x11]
	cmp	x11, x10
	b.ne	LBB33_2
; %bb.3:                                ;   in Loop: Header=BB33_1 Depth=1
	; InlineAsm Start
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	mul	x10, x10, x9
	; InlineAsm End
	ldr	x11, [x0, #16]
	stlr	x10, [x11]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB33_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi1ELb1EEv5Linesy    ; -- Begin function _Z6workerILi1ELb1EEv5Linesy
	.weak_definition	__Z6workerILi1ELb1EEv5Linesy
	.p2align	2
__Z6workerILi1ELb1EEv5Linesy:           ; @_Z6workerILi1ELb1EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
	mov	x9, #1                          ; =0x1
	movk	x9, #8192, lsl #48
LBB34_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB34_2 Depth 2
	add	x10, x1, x8
LBB34_2:                                ;   Parent Loop BB34_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x11, [x0]
	ldapr	x11, [x11]
	cmp	x11, x10
	b.ne	LBB34_2
; %bb.3:                                ;   in Loop: Header=BB34_1 Depth=1
	mov	x11, x10
	; InlineAsm Start
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	mul	x11, x11, x9
	; InlineAsm End
	ldr	x12, [x0, #16]
	stlr	x11, [x12]
	ldr	x11, [x0, #24]
	stlr	x10, [x11]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB34_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi2ELb0EEv5Linesy    ; -- Begin function _Z6workerILi2ELb0EEv5Linesy
	.weak_definition	__Z6workerILi2ELb0EEv5Linesy
	.p2align	2
__Z6workerILi2ELb0EEv5Linesy:           ; @_Z6workerILi2ELb0EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
LBB35_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB35_2 Depth 2
	add	x9, x1, x8
LBB35_2:                                ;   Parent Loop BB35_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x10, [x0]
	ldapr	x10, [x10]
	cmp	x10, x9
	b.ne	LBB35_2
; %bb.3:                                ;   in Loop: Header=BB35_1 Depth=1
	; InlineAsm Start
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	sub	x9, x9, #648
	; InlineAsm End
	ldr	x10, [x0, #16]
	; InlineAsm Start
	eor	x10, x10, x9
	eor	x10, x10, x9
	; InlineAsm End
	stlr	x9, [x10]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB35_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi2ELb1EEv5Linesy    ; -- Begin function _Z6workerILi2ELb1EEv5Linesy
	.weak_definition	__Z6workerILi2ELb1EEv5Linesy
	.p2align	2
__Z6workerILi2ELb1EEv5Linesy:           ; @_Z6workerILi2ELb1EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
LBB36_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB36_2 Depth 2
	add	x9, x1, x8
LBB36_2:                                ;   Parent Loop BB36_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x10, [x0]
	ldapr	x10, [x10]
	cmp	x10, x9
	b.ne	LBB36_2
; %bb.3:                                ;   in Loop: Header=BB36_1 Depth=1
	mov	x10, x9
	; InlineAsm Start
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	sub	x10, x10, #648
	; InlineAsm End
	ldr	x11, [x0, #16]
	; InlineAsm Start
	eor	x11, x11, x10
	eor	x11, x11, x10
	; InlineAsm End
	stlr	x10, [x11]
	ldr	x10, [x0, #24]
	stlr	x9, [x10]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB36_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi3ELb0EEv5Linesy    ; -- Begin function _Z6workerILi3ELb0EEv5Linesy
	.weak_definition	__Z6workerILi3ELb0EEv5Linesy
	.p2align	2
__Z6workerILi3ELb0EEv5Linesy:           ; @_Z6workerILi3ELb0EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
LBB37_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB37_2 Depth 2
	add	x9, x1, x8
LBB37_2:                                ;   Parent Loop BB37_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x10, [x0]
	ldapr	x10, [x10]
	cmp	x10, x9
	b.ne	LBB37_2
; %bb.3:                                ;   in Loop: Header=BB37_1 Depth=1
	; InlineAsm Start
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	add	x9, x9, #3
	sub	x9, x9, #720
	; InlineAsm End
	ldr	x10, [x0, #16]
	stlr	x9, [x10]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB37_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6workerILi3ELb1EEv5Linesy    ; -- Begin function _Z6workerILi3ELb1EEv5Linesy
	.weak_definition	__Z6workerILi3ELb1EEv5Linesy
	.p2align	2
__Z6workerILi3ELb1EEv5Linesy:           ; @_Z6workerILi3ELb1EEv5Linesy
	.cfi_startproc
; %bb.0:
	mov	w8, #1                          ; =0x1
LBB38_1:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB38_2 Depth 2
	add	x9, x1, x8
LBB38_2:                                ;   Parent Loop BB38_1 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldr	x10, [x0]
	ldapr	x10, [x10]
	cmp	x10, x9
	b.ne	LBB38_2
; %bb.3:                                ;   in Loop: Header=BB38_1 Depth=1
	mov	x10, x9
	; InlineAsm Start
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	add	x10, x10, #3
	sub	x10, x10, #720
	; InlineAsm End
	ldr	x11, [x0, #16]
	stlr	x10, [x11]
	ldr	x10, [x0, #24]
	stlr	x9, [x10]
	add	x8, x8, #1
	cmp	x8, #1281
	b.ne	LBB38_1
; %bb.4:
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi0EEv5LinesyR3Log   ; -- Begin function _Z6readerILi0EEv5LinesyR3Log
	.weak_definition	__Z6readerILi0EEv5LinesyR3Log
	.p2align	2
__Z6readerILi0EEv5LinesyR3Log:          ; @_Z6readerILi0EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x8, x1
	b	LBB39_2
LBB39_1:                                ;   in Loop: Header=BB39_2 Depth=1
	add	x22, x8, x22
	add	w25, w25, #1
	cmp	w25, #1280
	b.eq	LBB39_6
LBB39_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB39_5 Depth 2
	mov	x23, x8
	cmp	w25, #256
	b.ne	LBB39_4
; %bb.3:                                ;   in Loop: Header=BB39_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w24, #0                         ; =0x0
LBB39_4:                                ;   in Loop: Header=BB39_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #16]
	ldapr	x10, [x9]
	cmp	x10, x8
	cinc	w24, w24, eq
	b.eq	LBB39_1
LBB39_5:                                ;   Parent Loop BB39_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x9]
	cmp	x10, x8
	b.ne	LBB39_5
	b	LBB39_1
LBB39_6:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w24, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB39_9
; %bb.7:
	add	x8, x19, #1279
	cmp	x23, x8
	b.ne	LBB39_10
; %bb.8:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB39_9:
Lloh72:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh73:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh74:
	adrp	x1, l_.str@PAGE
Lloh75:
	add	x1, x1, l_.str@PAGEOFF
Lloh76:
	adrp	x3, l_.str.12@PAGE
Lloh77:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB39_10:
Lloh78:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh79:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh80:
	adrp	x1, l_.str@PAGE
Lloh81:
	add	x1, x1, l_.str@PAGEOFF
Lloh82:
	adrp	x3, l_.str.13@PAGE
Lloh83:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh76, Lloh77
	.loh AdrpAdd	Lloh74, Lloh75
	.loh AdrpAdd	Lloh72, Lloh73
	.loh AdrpAdd	Lloh82, Lloh83
	.loh AdrpAdd	Lloh80, Lloh81
	.loh AdrpAdd	Lloh78, Lloh79
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi1EEv5LinesyR3Log   ; -- Begin function _Z6readerILi1EEv5LinesyR3Log
	.weak_definition	__Z6readerILi1EEv5LinesyR3Log
	.p2align	2
__Z6readerILi1EEv5LinesyR3Log:          ; @_Z6readerILi1EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x8, x1
	b	LBB40_2
LBB40_1:                                ;   in Loop: Header=BB40_2 Depth=1
	add	x22, x8, x22
	add	w25, w25, #1
	cmp	w25, #1280
	b.eq	LBB40_6
LBB40_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB40_5 Depth 2
	mov	x23, x8
	cmp	w25, #256
	b.ne	LBB40_4
; %bb.3:                                ;   in Loop: Header=BB40_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w24, #0                         ; =0x0
LBB40_4:                                ;   in Loop: Header=BB40_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x10, [x21, #16]
	mov	x9, x23
	; InlineAsm Start
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x10, x9, lsr #32
	; InlineAsm End
	ldapr	x10, [x9]
	cmp	x10, x8
	cinc	w24, w24, eq
	b.eq	LBB40_1
LBB40_5:                                ;   Parent Loop BB40_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x9]
	cmp	x10, x8
	b.ne	LBB40_5
	b	LBB40_1
LBB40_6:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w24, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB40_9
; %bb.7:
	add	x8, x19, #1279
	cmp	x23, x8
	b.ne	LBB40_10
; %bb.8:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB40_9:
Lloh84:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh85:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh86:
	adrp	x1, l_.str@PAGE
Lloh87:
	add	x1, x1, l_.str@PAGEOFF
Lloh88:
	adrp	x3, l_.str.12@PAGE
Lloh89:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB40_10:
Lloh90:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh91:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh92:
	adrp	x1, l_.str@PAGE
Lloh93:
	add	x1, x1, l_.str@PAGEOFF
Lloh94:
	adrp	x3, l_.str.13@PAGE
Lloh95:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh88, Lloh89
	.loh AdrpAdd	Lloh86, Lloh87
	.loh AdrpAdd	Lloh84, Lloh85
	.loh AdrpAdd	Lloh94, Lloh95
	.loh AdrpAdd	Lloh92, Lloh93
	.loh AdrpAdd	Lloh90, Lloh91
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi2EEv5LinesyR3Log   ; -- Begin function _Z6readerILi2EEv5LinesyR3Log
	.weak_definition	__Z6readerILi2EEv5LinesyR3Log
	.p2align	2
__Z6readerILi2EEv5LinesyR3Log:          ; @_Z6readerILi2EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x24, x23, [sp, #-64]!           ; 16-byte Folded Spill
	stp	x22, x21, [sp, #16]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #32]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #48]             ; 16-byte Folded Spill
	add	x29, sp, #48
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	w22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x8, x1
	b	LBB41_2
LBB41_1:                                ;   in Loop: Header=BB41_2 Depth=1
	add	w23, w23, #1
	cmp	w23, #1280
	b.eq	LBB41_6
LBB41_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB41_5 Depth 2
	mov	x24, x8
	cmp	w23, #256
	b.ne	LBB41_4
; %bb.3:                                ;   in Loop: Header=BB41_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w22, #0                         ; =0x0
LBB41_4:                                ;   in Loop: Header=BB41_2 Depth=1
	add	x8, x24, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	ldapr	x10, [x9]
	cmp	x10, x8
	cinc	w22, w22, eq
	b.eq	LBB41_1
LBB41_5:                                ;   Parent Loop BB41_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x9]
	cmp	x10, x8
	b.ne	LBB41_5
	b	LBB41_1
LBB41_6:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w22, [x20, #8]
	add	x8, x19, #1279
	cmp	x24, x8
	b.ne	LBB41_8
; %bb.7:
	ldp	x29, x30, [sp, #48]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #32]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #16]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp], #64             ; 16-byte Folded Reload
	ret
LBB41_8:
Lloh96:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh97:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh98:
	adrp	x1, l_.str@PAGE
Lloh99:
	add	x1, x1, l_.str@PAGEOFF
Lloh100:
	adrp	x3, l_.str.13@PAGE
Lloh101:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh100, Lloh101
	.loh AdrpAdd	Lloh98, Lloh99
	.loh AdrpAdd	Lloh96, Lloh97
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi3EEv5LinesyR3Log   ; -- Begin function _Z6readerILi3EEv5LinesyR3Log
	.weak_definition	__Z6readerILi3EEv5LinesyR3Log
	.p2align	2
__Z6readerILi3EEv5LinesyR3Log:          ; @_Z6readerILi3EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x24, x23, [sp, #-64]!           ; 16-byte Folded Spill
	stp	x22, x21, [sp, #16]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #32]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #48]             ; 16-byte Folded Spill
	add	x29, sp, #48
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	.cfi_offset w21, -40
	.cfi_offset w22, -48
	.cfi_offset w23, -56
	.cfi_offset w24, -64
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	w22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x8, x1
	b	LBB42_2
LBB42_1:                                ;   in Loop: Header=BB42_2 Depth=1
	add	w23, w23, #1
	cmp	w23, #1280
	b.eq	LBB42_6
LBB42_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB42_5 Depth 2
	mov	x24, x8
	cmp	w23, #256
	b.ne	LBB42_4
; %bb.3:                                ;   in Loop: Header=BB42_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w22, #0                         ; =0x0
LBB42_4:                                ;   in Loop: Header=BB42_2 Depth=1
	add	x8, x24, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x10, [x21, #24]
	mov	x9, x24
	; InlineAsm Start
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x10, x9, lsr #32
	; InlineAsm End
	ldapr	x10, [x9]
	cmp	x10, x8
	cinc	w22, w22, eq
	b.eq	LBB42_1
LBB42_5:                                ;   Parent Loop BB42_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x9]
	cmp	x10, x8
	b.ne	LBB42_5
	b	LBB42_1
LBB42_6:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w22, [x20, #8]
	add	x8, x19, #1279
	cmp	x24, x8
	b.ne	LBB42_8
; %bb.7:
	ldp	x29, x30, [sp, #48]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #32]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #16]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp], #64             ; 16-byte Folded Reload
	ret
LBB42_8:
Lloh102:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh103:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh104:
	adrp	x1, l_.str@PAGE
Lloh105:
	add	x1, x1, l_.str@PAGEOFF
Lloh106:
	adrp	x3, l_.str.13@PAGE
Lloh107:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh106, Lloh107
	.loh AdrpAdd	Lloh104, Lloh105
	.loh AdrpAdd	Lloh102, Lloh103
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi4EEv5LinesyR3Log   ; -- Begin function _Z6readerILi4EEv5LinesyR3Log
	.weak_definition	__Z6readerILi4EEv5LinesyR3Log
	.p2align	2
__Z6readerILi4EEv5LinesyR3Log:          ; @_Z6readerILi4EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x8, x1
	b	LBB43_2
LBB43_1:                                ;   in Loop: Header=BB43_2 Depth=1
	ldr	x9, [x21, #16]
	ldapr	x9, [x9]
	add	x22, x9, x22
	add	w25, w25, #1
	cmp	w25, #1280
	b.eq	LBB43_6
LBB43_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB43_5 Depth 2
	mov	x23, x8
	cmp	w25, #256
	b.ne	LBB43_4
; %bb.3:                                ;   in Loop: Header=BB43_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w24, #0                         ; =0x0
LBB43_4:                                ;   in Loop: Header=BB43_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	ldapr	x10, [x9]
	cmp	x10, x8
	cinc	w24, w24, eq
	b.eq	LBB43_1
LBB43_5:                                ;   Parent Loop BB43_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x9]
	cmp	x10, x8
	b.ne	LBB43_5
	b	LBB43_1
LBB43_6:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w24, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB43_9
; %bb.7:
	add	x8, x19, #1279
	cmp	x23, x8
	b.ne	LBB43_10
; %bb.8:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB43_9:
Lloh108:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh109:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh110:
	adrp	x1, l_.str@PAGE
Lloh111:
	add	x1, x1, l_.str@PAGEOFF
Lloh112:
	adrp	x3, l_.str.12@PAGE
Lloh113:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB43_10:
Lloh114:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh115:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh116:
	adrp	x1, l_.str@PAGE
Lloh117:
	add	x1, x1, l_.str@PAGEOFF
Lloh118:
	adrp	x3, l_.str.13@PAGE
Lloh119:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh112, Lloh113
	.loh AdrpAdd	Lloh110, Lloh111
	.loh AdrpAdd	Lloh108, Lloh109
	.loh AdrpAdd	Lloh118, Lloh119
	.loh AdrpAdd	Lloh116, Lloh117
	.loh AdrpAdd	Lloh114, Lloh115
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi5EEv5LinesyR3Log   ; -- Begin function _Z6readerILi5EEv5LinesyR3Log
	.weak_definition	__Z6readerILi5EEv5LinesyR3Log
	.p2align	2
__Z6readerILi5EEv5LinesyR3Log:          ; @_Z6readerILi5EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x8, x1
	b	LBB44_2
LBB44_1:                                ;   in Loop: Header=BB44_2 Depth=1
	ldr	x9, [x21, #16]
	ldapr	x9, [x9]
	add	x22, x9, x22
	add	w25, w25, #1
	cmp	w25, #1280
	b.eq	LBB44_6
LBB44_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB44_5 Depth 2
	mov	x23, x8
	cmp	w25, #256
	b.ne	LBB44_4
; %bb.3:                                ;   in Loop: Header=BB44_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w24, #0                         ; =0x0
LBB44_4:                                ;   in Loop: Header=BB44_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x10, [x21, #24]
	mov	x9, x23
	; InlineAsm Start
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x9, #1
	add	x9, x10, x9, lsr #32
	; InlineAsm End
	ldapr	x10, [x9]
	cmp	x10, x8
	cinc	w24, w24, eq
	b.eq	LBB44_1
LBB44_5:                                ;   Parent Loop BB44_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x10, [x9]
	cmp	x10, x8
	b.ne	LBB44_5
	b	LBB44_1
LBB44_6:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w24, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB44_9
; %bb.7:
	add	x8, x19, #1279
	cmp	x23, x8
	b.ne	LBB44_10
; %bb.8:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB44_9:
Lloh120:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh121:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh122:
	adrp	x1, l_.str@PAGE
Lloh123:
	add	x1, x1, l_.str@PAGEOFF
Lloh124:
	adrp	x3, l_.str.12@PAGE
Lloh125:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB44_10:
Lloh126:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh127:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh128:
	adrp	x1, l_.str@PAGE
Lloh129:
	add	x1, x1, l_.str@PAGEOFF
Lloh130:
	adrp	x3, l_.str.13@PAGE
Lloh131:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh124, Lloh125
	.loh AdrpAdd	Lloh122, Lloh123
	.loh AdrpAdd	Lloh120, Lloh121
	.loh AdrpAdd	Lloh130, Lloh131
	.loh AdrpAdd	Lloh128, Lloh129
	.loh AdrpAdd	Lloh126, Lloh127
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi6EEv5LinesyR3Log   ; -- Begin function _Z6readerILi6EEv5LinesyR3Log
	.weak_definition	__Z6readerILi6EEv5LinesyR3Log
	.p2align	2
__Z6readerILi6EEv5LinesyR3Log:          ; @_Z6readerILi6EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	w26, #1280                      ; =0x500
	mov	x23, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB45_2
LBB45_1:                                ;   in Loop: Header=BB45_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #16]
	mov	x10, x24
	; InlineAsm Start
Ltmp81:
	ldapr	x23, [x9]
	add	x10, x10, #1
	cmp	x23, x8
	b.ne	Ltmp81
	; InlineAsm End
	cmp	x10, #1
	cinc	w25, w25, eq
	add	x22, x23, x22
	subs	w26, w26, #1
	b.eq	LBB45_4
LBB45_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w26, #1024
	b.ne	LBB45_1
; %bb.3:                                ;   in Loop: Header=BB45_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w25, #0                         ; =0x0
	b	LBB45_1
LBB45_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w25, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB45_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x23, x8
	b.ne	LBB45_8
; %bb.6:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB45_7:
Lloh132:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh133:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh134:
	adrp	x1, l_.str@PAGE
Lloh135:
	add	x1, x1, l_.str@PAGEOFF
Lloh136:
	adrp	x3, l_.str.12@PAGE
Lloh137:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB45_8:
Lloh138:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh139:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh140:
	adrp	x1, l_.str@PAGE
Lloh141:
	add	x1, x1, l_.str@PAGEOFF
Lloh142:
	adrp	x3, l_.str.13@PAGE
Lloh143:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh136, Lloh137
	.loh AdrpAdd	Lloh134, Lloh135
	.loh AdrpAdd	Lloh132, Lloh133
	.loh AdrpAdd	Lloh142, Lloh143
	.loh AdrpAdd	Lloh140, Lloh141
	.loh AdrpAdd	Lloh138, Lloh139
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi7EEv5LinesyR3Log   ; -- Begin function _Z6readerILi7EEv5LinesyR3Log
	.weak_definition	__Z6readerILi7EEv5LinesyR3Log
	.p2align	2
__Z6readerILi7EEv5LinesyR3Log:          ; @_Z6readerILi7EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x28, x27, [sp, #-96]!           ; 16-byte Folded Spill
	stp	x26, x25, [sp, #16]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #32]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #48]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #64]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #80]             ; 16-byte Folded Spill
	add	x29, sp, #80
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
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x23, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	w25, #1280                      ; =0x500
	mov	x26, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB46_2
LBB46_1:                                ;   in Loop: Header=BB46_2 Depth=1
	add	x8, x26, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #16]
	; InlineAsm Start
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x9, x26, lsr #32
	; InlineAsm End
	mov	x9, x23
	; InlineAsm Start
Ltmp82:
	ldapr	x27, [x26]
	add	x9, x9, #1
	cmp	x27, x8
	b.ne	Ltmp82
	; InlineAsm End
	cmp	x9, #1
	cinc	w24, w24, eq
	add	x22, x27, x22
	mov	x26, x27
	subs	w25, w25, #1
	b.eq	LBB46_4
LBB46_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w25, #1024
	b.ne	LBB46_1
; %bb.3:                                ;   in Loop: Header=BB46_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w24, #0                         ; =0x0
	b	LBB46_1
LBB46_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w24, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB46_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x27, x8
	b.ne	LBB46_8
; %bb.6:
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #48]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #32]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #16]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp], #96             ; 16-byte Folded Reload
	ret
LBB46_7:
Lloh144:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh145:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh146:
	adrp	x1, l_.str@PAGE
Lloh147:
	add	x1, x1, l_.str@PAGEOFF
Lloh148:
	adrp	x3, l_.str.12@PAGE
Lloh149:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB46_8:
Lloh150:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh151:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh152:
	adrp	x1, l_.str@PAGE
Lloh153:
	add	x1, x1, l_.str@PAGEOFF
Lloh154:
	adrp	x3, l_.str.13@PAGE
Lloh155:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh148, Lloh149
	.loh AdrpAdd	Lloh146, Lloh147
	.loh AdrpAdd	Lloh144, Lloh145
	.loh AdrpAdd	Lloh154, Lloh155
	.loh AdrpAdd	Lloh152, Lloh153
	.loh AdrpAdd	Lloh150, Lloh151
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi8EEv5LinesyR3Log   ; -- Begin function _Z6readerILi8EEv5LinesyR3Log
	.weak_definition	__Z6readerILi8EEv5LinesyR3Log
	.p2align	2
__Z6readerILi8EEv5LinesyR3Log:          ; @_Z6readerILi8EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	w24, #1280                      ; =0x500
	mov	x25, x1
	mov	x0, #0                          ; =0x0
	b	LBB47_2
LBB47_1:                                ;   in Loop: Header=BB47_2 Depth=1
	add	x8, x25, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	mov	x10, x22
	; InlineAsm Start
Ltmp83:
	ldapr	x25, [x9]
	add	x10, x10, #1
	cmp	x25, x8
	b.ne	Ltmp83
	; InlineAsm End
	cmp	x10, #1
	cinc	w23, w23, eq
	subs	w24, w24, #1
	b.eq	LBB47_4
LBB47_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w24, #1024
	b.ne	LBB47_1
; %bb.3:                                ;   in Loop: Header=BB47_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w23, #0                         ; =0x0
	b	LBB47_1
LBB47_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w23, [x20, #8]
	add	x8, x19, #1280
	cmp	x25, x8
	b.ne	LBB47_6
; %bb.5:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB47_6:
Lloh156:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh157:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh158:
	adrp	x1, l_.str@PAGE
Lloh159:
	add	x1, x1, l_.str@PAGEOFF
Lloh160:
	adrp	x3, l_.str.13@PAGE
Lloh161:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh160, Lloh161
	.loh AdrpAdd	Lloh158, Lloh159
	.loh AdrpAdd	Lloh156, Lloh157
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi9EEv5LinesyR3Log   ; -- Begin function _Z6readerILi9EEv5LinesyR3Log
	.weak_definition	__Z6readerILi9EEv5LinesyR3Log
	.p2align	2
__Z6readerILi9EEv5LinesyR3Log:          ; @_Z6readerILi9EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	w24, #1280                      ; =0x500
	mov	x25, x1
	mov	x0, #0                          ; =0x0
	b	LBB48_2
LBB48_1:                                ;   in Loop: Header=BB48_2 Depth=1
	add	x8, x25, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	; InlineAsm Start
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x9, x25, lsr #32
	; InlineAsm End
	mov	x9, x22
	; InlineAsm Start
Ltmp84:
	ldapr	x26, [x25]
	add	x9, x9, #1
	cmp	x26, x8
	b.ne	Ltmp84
	; InlineAsm End
	cmp	x9, #1
	cinc	w23, w23, eq
	mov	x25, x26
	subs	w24, w24, #1
	b.eq	LBB48_4
LBB48_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w24, #1024
	b.ne	LBB48_1
; %bb.3:                                ;   in Loop: Header=BB48_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w23, #0                         ; =0x0
	b	LBB48_1
LBB48_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w23, [x20, #8]
	add	x8, x19, #1280
	cmp	x26, x8
	b.ne	LBB48_6
; %bb.5:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB48_6:
Lloh162:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh163:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh164:
	adrp	x1, l_.str@PAGE
Lloh165:
	add	x1, x1, l_.str@PAGEOFF
Lloh166:
	adrp	x3, l_.str.13@PAGE
Lloh167:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh166, Lloh167
	.loh AdrpAdd	Lloh164, Lloh165
	.loh AdrpAdd	Lloh162, Lloh163
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi10EEv5LinesyR3Log  ; -- Begin function _Z6readerILi10EEv5LinesyR3Log
	.weak_definition	__Z6readerILi10EEv5LinesyR3Log
	.p2align	2
__Z6readerILi10EEv5LinesyR3Log:         ; @_Z6readerILi10EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	w26, #1280                      ; =0x500
	mov	x23, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB49_2
LBB49_1:                                ;   in Loop: Header=BB49_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	mov	x10, x24
	; InlineAsm Start
Ltmp85:
	ldapr	x23, [x9]
	add	x10, x10, #1
	cmp	x23, x8
	b.ne	Ltmp85
	; InlineAsm End
	cmp	x10, #1
	cinc	w25, w25, eq
	ldr	x8, [x21, #16]
	ldapr	x8, [x8]
	add	x22, x8, x22
	subs	w26, w26, #1
	b.eq	LBB49_4
LBB49_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w26, #1024
	b.ne	LBB49_1
; %bb.3:                                ;   in Loop: Header=BB49_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w25, #0                         ; =0x0
	b	LBB49_1
LBB49_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w25, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB49_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x23, x8
	b.ne	LBB49_8
; %bb.6:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB49_7:
Lloh168:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh169:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh170:
	adrp	x1, l_.str@PAGE
Lloh171:
	add	x1, x1, l_.str@PAGEOFF
Lloh172:
	adrp	x3, l_.str.12@PAGE
Lloh173:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB49_8:
Lloh174:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh175:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh176:
	adrp	x1, l_.str@PAGE
Lloh177:
	add	x1, x1, l_.str@PAGEOFF
Lloh178:
	adrp	x3, l_.str.13@PAGE
Lloh179:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh172, Lloh173
	.loh AdrpAdd	Lloh170, Lloh171
	.loh AdrpAdd	Lloh168, Lloh169
	.loh AdrpAdd	Lloh178, Lloh179
	.loh AdrpAdd	Lloh176, Lloh177
	.loh AdrpAdd	Lloh174, Lloh175
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi11EEv5LinesyR3Log  ; -- Begin function _Z6readerILi11EEv5LinesyR3Log
	.weak_definition	__Z6readerILi11EEv5LinesyR3Log
	.p2align	2
__Z6readerILi11EEv5LinesyR3Log:         ; @_Z6readerILi11EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x28, x27, [sp, #-96]!           ; 16-byte Folded Spill
	stp	x26, x25, [sp, #16]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #32]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #48]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #64]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #80]             ; 16-byte Folded Spill
	add	x29, sp, #80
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
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x23, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	w25, #1280                      ; =0x500
	mov	x26, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB50_2
LBB50_1:                                ;   in Loop: Header=BB50_2 Depth=1
	add	x8, x26, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	; InlineAsm Start
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x9, x26, lsr #32
	; InlineAsm End
	mov	x9, x23
	; InlineAsm Start
Ltmp86:
	ldapr	x27, [x26]
	add	x9, x9, #1
	cmp	x27, x8
	b.ne	Ltmp86
	; InlineAsm End
	cmp	x9, #1
	cinc	w24, w24, eq
	ldr	x8, [x21, #16]
	; InlineAsm Start
	eor	x8, x8, x27
	eor	x8, x8, x27
	; InlineAsm End
	ldapr	x8, [x8]
	add	x22, x8, x22
	mov	x26, x27
	subs	w25, w25, #1
	b.eq	LBB50_4
LBB50_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w25, #1024
	b.ne	LBB50_1
; %bb.3:                                ;   in Loop: Header=BB50_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w24, #0                         ; =0x0
	b	LBB50_1
LBB50_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w24, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB50_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x27, x8
	b.ne	LBB50_8
; %bb.6:
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #48]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #32]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #16]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp], #96             ; 16-byte Folded Reload
	ret
LBB50_7:
Lloh180:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh181:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh182:
	adrp	x1, l_.str@PAGE
Lloh183:
	add	x1, x1, l_.str@PAGEOFF
Lloh184:
	adrp	x3, l_.str.12@PAGE
Lloh185:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB50_8:
Lloh186:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh187:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh188:
	adrp	x1, l_.str@PAGE
Lloh189:
	add	x1, x1, l_.str@PAGEOFF
Lloh190:
	adrp	x3, l_.str.13@PAGE
Lloh191:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh184, Lloh185
	.loh AdrpAdd	Lloh182, Lloh183
	.loh AdrpAdd	Lloh180, Lloh181
	.loh AdrpAdd	Lloh190, Lloh191
	.loh AdrpAdd	Lloh188, Lloh189
	.loh AdrpAdd	Lloh186, Lloh187
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi12EEv5LinesyR3Log  ; -- Begin function _Z6readerILi12EEv5LinesyR3Log
	.weak_definition	__Z6readerILi12EEv5LinesyR3Log
	.p2align	2
__Z6readerILi12EEv5LinesyR3Log:         ; @_Z6readerILi12EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	w26, #1280                      ; =0x500
	mov	x23, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB51_2
LBB51_1:                                ;   in Loop: Header=BB51_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #16]
	mov	x10, x24
	; InlineAsm Start
Ltmp87:
	ldapr	x23, [x9]
	add	x10, x10, #1
	cmp	x23, x8
	b.ne	Ltmp87
	; InlineAsm End
	cmp	x10, #1
	cinc	w25, w25, eq
	add	x22, x23, x22
	subs	w26, w26, #1
	b.eq	LBB51_4
LBB51_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w26, #1024
	b.ne	LBB51_1
; %bb.3:                                ;   in Loop: Header=BB51_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w25, #0                         ; =0x0
	b	LBB51_1
LBB51_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w25, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB51_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x23, x8
	b.ne	LBB51_8
; %bb.6:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB51_7:
Lloh192:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh193:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh194:
	adrp	x1, l_.str@PAGE
Lloh195:
	add	x1, x1, l_.str@PAGEOFF
Lloh196:
	adrp	x3, l_.str.12@PAGE
Lloh197:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB51_8:
Lloh198:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh199:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh200:
	adrp	x1, l_.str@PAGE
Lloh201:
	add	x1, x1, l_.str@PAGEOFF
Lloh202:
	adrp	x3, l_.str.13@PAGE
Lloh203:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh196, Lloh197
	.loh AdrpAdd	Lloh194, Lloh195
	.loh AdrpAdd	Lloh192, Lloh193
	.loh AdrpAdd	Lloh202, Lloh203
	.loh AdrpAdd	Lloh200, Lloh201
	.loh AdrpAdd	Lloh198, Lloh199
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi13EEv5LinesyR3Log  ; -- Begin function _Z6readerILi13EEv5LinesyR3Log
	.weak_definition	__Z6readerILi13EEv5LinesyR3Log
	.p2align	2
__Z6readerILi13EEv5LinesyR3Log:         ; @_Z6readerILi13EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x25, x1
	b	LBB52_2
LBB52_1:                                ;   in Loop: Header=BB52_2 Depth=1
	; InlineAsm Start
	; InlineAsm End
	add	x22, x26, x22
	add	w24, w24, #1
	mov	x25, x26
	cmp	w24, #1280
	b.eq	LBB52_6
LBB52_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB52_5 Depth 2
	cmp	w24, #256
	b.ne	LBB52_4
; %bb.3:                                ;   in Loop: Header=BB52_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w23, #0                         ; =0x0
LBB52_4:                                ;   in Loop: Header=BB52_2 Depth=1
	add	x26, x25, #1
	ldr	x8, [x21]
	stlr	x26, [x8]
	ldr	x8, [x21, #8]
	stlr	x26, [x8]
	ldr	x8, [x21, #16]
	; InlineAsm Start
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x8, x25, lsr #32
	; InlineAsm End
	ldapr	x8, [x25]
	cmp	x8, x26
	cinc	w23, w23, eq
	b.eq	LBB52_1
LBB52_5:                                ;   Parent Loop BB52_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	ldapr	x8, [x25]
	cmp	x8, x26
	b.ne	LBB52_5
	b	LBB52_1
LBB52_6:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w23, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB52_9
; %bb.7:
	add	x8, x19, #1280
	cmp	x26, x8
	b.ne	LBB52_10
; %bb.8:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB52_9:
Lloh204:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh205:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh206:
	adrp	x1, l_.str@PAGE
Lloh207:
	add	x1, x1, l_.str@PAGEOFF
Lloh208:
	adrp	x3, l_.str.12@PAGE
Lloh209:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB52_10:
Lloh210:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh211:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh212:
	adrp	x1, l_.str@PAGE
Lloh213:
	add	x1, x1, l_.str@PAGEOFF
Lloh214:
	adrp	x3, l_.str.13@PAGE
Lloh215:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh208, Lloh209
	.loh AdrpAdd	Lloh206, Lloh207
	.loh AdrpAdd	Lloh204, Lloh205
	.loh AdrpAdd	Lloh214, Lloh215
	.loh AdrpAdd	Lloh212, Lloh213
	.loh AdrpAdd	Lloh210, Lloh211
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi14EEv5LinesyR3Log  ; -- Begin function _Z6readerILi14EEv5LinesyR3Log
	.weak_definition	__Z6readerILi14EEv5LinesyR3Log
	.p2align	2
__Z6readerILi14EEv5LinesyR3Log:         ; @_Z6readerILi14EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	w24, #1280                      ; =0x500
	mov	x25, x1
	mov	x0, #0                          ; =0x0
	b	LBB53_2
LBB53_1:                                ;   in Loop: Header=BB53_2 Depth=1
	add	x8, x25, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	mov	x10, x22
	; InlineAsm Start
Ltmp88:
	ldapr	x25, [x9]
	add	x10, x10, #1
	cmp	x25, x8
	b.ne	Ltmp88
	; InlineAsm End
	cmp	x10, #1
	cinc	w23, w23, eq
	subs	w24, w24, #1
	b.eq	LBB53_4
LBB53_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w24, #1024
	b.ne	LBB53_1
; %bb.3:                                ;   in Loop: Header=BB53_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w23, #0                         ; =0x0
	b	LBB53_1
LBB53_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w23, [x20, #8]
	add	x8, x19, #1280
	cmp	x25, x8
	b.ne	LBB53_6
; %bb.5:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB53_6:
Lloh216:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh217:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh218:
	adrp	x1, l_.str@PAGE
Lloh219:
	add	x1, x1, l_.str@PAGEOFF
Lloh220:
	adrp	x3, l_.str.13@PAGE
Lloh221:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh220, Lloh221
	.loh AdrpAdd	Lloh218, Lloh219
	.loh AdrpAdd	Lloh216, Lloh217
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi15EEv5LinesyR3Log  ; -- Begin function _Z6readerILi15EEv5LinesyR3Log
	.weak_definition	__Z6readerILi15EEv5LinesyR3Log
	.p2align	2
__Z6readerILi15EEv5LinesyR3Log:         ; @_Z6readerILi15EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	w24, #1280                      ; =0x500
	mov	x25, x1
	mov	x0, #0                          ; =0x0
	b	LBB54_2
LBB54_1:                                ;   in Loop: Header=BB54_2 Depth=1
	add	x8, x25, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	; InlineAsm Start
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x25, #1
	add	x25, x9, x25, lsr #32
	; InlineAsm End
	mov	x9, x22
	; InlineAsm Start
Ltmp89:
	ldapr	x26, [x25]
	add	x9, x9, #1
	cmp	x26, x8
	b.ne	Ltmp89
	; InlineAsm End
	cmp	x9, #1
	cinc	w23, w23, eq
	mov	x25, x26
	subs	w24, w24, #1
	b.eq	LBB54_4
LBB54_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w24, #1024
	b.ne	LBB54_1
; %bb.3:                                ;   in Loop: Header=BB54_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w23, #0                         ; =0x0
	b	LBB54_1
LBB54_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w23, [x20, #8]
	add	x8, x19, #1280
	cmp	x26, x8
	b.ne	LBB54_6
; %bb.5:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB54_6:
Lloh222:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh223:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh224:
	adrp	x1, l_.str@PAGE
Lloh225:
	add	x1, x1, l_.str@PAGEOFF
Lloh226:
	adrp	x3, l_.str.13@PAGE
Lloh227:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh226, Lloh227
	.loh AdrpAdd	Lloh224, Lloh225
	.loh AdrpAdd	Lloh222, Lloh223
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi16EEv5LinesyR3Log  ; -- Begin function _Z6readerILi16EEv5LinesyR3Log
	.weak_definition	__Z6readerILi16EEv5LinesyR3Log
	.p2align	2
__Z6readerILi16EEv5LinesyR3Log:         ; @_Z6readerILi16EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	w26, #1280                      ; =0x500
	mov	x23, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB55_2
LBB55_1:                                ;   in Loop: Header=BB55_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	mov	x10, x24
	; InlineAsm Start
Ltmp90:
	ldapr	x23, [x9]
	add	x10, x10, #1
	cmp	x23, x8
	b.ne	Ltmp90
	; InlineAsm End
	cmp	x10, #1
	cinc	w25, w25, eq
	ldr	x8, [x21, #16]
	ldapr	x8, [x8]
	add	x22, x8, x22
	subs	w26, w26, #1
	b.eq	LBB55_4
LBB55_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w26, #1024
	b.ne	LBB55_1
; %bb.3:                                ;   in Loop: Header=BB55_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w25, #0                         ; =0x0
	b	LBB55_1
LBB55_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w25, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB55_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x23, x8
	b.ne	LBB55_8
; %bb.6:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB55_7:
Lloh228:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh229:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh230:
	adrp	x1, l_.str@PAGE
Lloh231:
	add	x1, x1, l_.str@PAGEOFF
Lloh232:
	adrp	x3, l_.str.12@PAGE
Lloh233:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB55_8:
Lloh234:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh235:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh236:
	adrp	x1, l_.str@PAGE
Lloh237:
	add	x1, x1, l_.str@PAGEOFF
Lloh238:
	adrp	x3, l_.str.13@PAGE
Lloh239:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh232, Lloh233
	.loh AdrpAdd	Lloh230, Lloh231
	.loh AdrpAdd	Lloh228, Lloh229
	.loh AdrpAdd	Lloh238, Lloh239
	.loh AdrpAdd	Lloh236, Lloh237
	.loh AdrpAdd	Lloh234, Lloh235
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi17EEv5LinesyR3Log  ; -- Begin function _Z6readerILi17EEv5LinesyR3Log
	.weak_definition	__Z6readerILi17EEv5LinesyR3Log
	.p2align	2
__Z6readerILi17EEv5LinesyR3Log:         ; @_Z6readerILi17EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x28, x27, [sp, #-96]!           ; 16-byte Folded Spill
	stp	x26, x25, [sp, #16]             ; 16-byte Folded Spill
	stp	x24, x23, [sp, #32]             ; 16-byte Folded Spill
	stp	x22, x21, [sp, #48]             ; 16-byte Folded Spill
	stp	x20, x19, [sp, #64]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #80]             ; 16-byte Folded Spill
	add	x29, sp, #80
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
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x23, #0                         ; =0x0
	mov	w24, #0                         ; =0x0
	mov	w25, #1280                      ; =0x500
	mov	x26, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB56_2
LBB56_1:                                ;   in Loop: Header=BB56_2 Depth=1
	add	x8, x26, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	; InlineAsm Start
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x9, x26, lsr #32
	; InlineAsm End
	mov	x9, x23
	; InlineAsm Start
Ltmp91:
	ldapr	x27, [x26]
	add	x9, x9, #1
	cmp	x27, x8
	b.ne	Ltmp91
	; InlineAsm End
	cmp	x9, #1
	cinc	w24, w24, eq
	ldr	x8, [x21, #16]
	ldapr	x8, [x8]
	add	x22, x8, x22
	mov	x26, x27
	subs	w25, w25, #1
	b.eq	LBB56_4
LBB56_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w25, #1024
	b.ne	LBB56_1
; %bb.3:                                ;   in Loop: Header=BB56_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w24, #0                         ; =0x0
	b	LBB56_1
LBB56_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w24, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB56_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x27, x8
	b.ne	LBB56_8
; %bb.6:
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #48]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #32]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #16]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp], #96             ; 16-byte Folded Reload
	ret
LBB56_7:
Lloh240:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh241:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh242:
	adrp	x1, l_.str@PAGE
Lloh243:
	add	x1, x1, l_.str@PAGEOFF
Lloh244:
	adrp	x3, l_.str.12@PAGE
Lloh245:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB56_8:
Lloh246:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh247:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh248:
	adrp	x1, l_.str@PAGE
Lloh249:
	add	x1, x1, l_.str@PAGEOFF
Lloh250:
	adrp	x3, l_.str.13@PAGE
Lloh251:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh244, Lloh245
	.loh AdrpAdd	Lloh242, Lloh243
	.loh AdrpAdd	Lloh240, Lloh241
	.loh AdrpAdd	Lloh250, Lloh251
	.loh AdrpAdd	Lloh248, Lloh249
	.loh AdrpAdd	Lloh246, Lloh247
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi18EEv5LinesyR3Log  ; -- Begin function _Z6readerILi18EEv5LinesyR3Log
	.weak_definition	__Z6readerILi18EEv5LinesyR3Log
	.p2align	2
__Z6readerILi18EEv5LinesyR3Log:         ; @_Z6readerILi18EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	w26, #1280                      ; =0x500
	mov	x23, x1
	mov	x22, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB57_2
LBB57_1:                                ;   in Loop: Header=BB57_2 Depth=1
	add	x8, x23, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #16]
	mov	x10, x24
	; InlineAsm Start
Ltmp92:
	ldapr	x23, [x9]
	add	x10, x10, #1
	cmp	x23, x8
	b.ne	Ltmp92
	; InlineAsm End
	cmp	x10, #1
	cinc	w25, w25, eq
	add	x22, x23, x22
	subs	w26, w26, #1
	b.eq	LBB57_4
LBB57_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w26, #1024
	b.ne	LBB57_1
; %bb.3:                                ;   in Loop: Header=BB57_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w25, #0                         ; =0x0
	b	LBB57_1
LBB57_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w25, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB57_7
; %bb.5:
	add	x8, x19, #1280
	cmp	x23, x8
	b.ne	LBB57_8
; %bb.6:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB57_7:
Lloh252:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh253:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh254:
	adrp	x1, l_.str@PAGE
Lloh255:
	add	x1, x1, l_.str@PAGEOFF
Lloh256:
	adrp	x3, l_.str.12@PAGE
Lloh257:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB57_8:
Lloh258:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh259:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh260:
	adrp	x1, l_.str@PAGE
Lloh261:
	add	x1, x1, l_.str@PAGEOFF
Lloh262:
	adrp	x3, l_.str.13@PAGE
Lloh263:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh256, Lloh257
	.loh AdrpAdd	Lloh254, Lloh255
	.loh AdrpAdd	Lloh252, Lloh253
	.loh AdrpAdd	Lloh262, Lloh263
	.loh AdrpAdd	Lloh260, Lloh261
	.loh AdrpAdd	Lloh258, Lloh259
	.cfi_endproc
                                        ; -- End function
	.globl	__Z6readerILi19EEv5LinesyR3Log  ; -- Begin function _Z6readerILi19EEv5LinesyR3Log
	.weak_definition	__Z6readerILi19EEv5LinesyR3Log
	.p2align	2
__Z6readerILi19EEv5LinesyR3Log:         ; @_Z6readerILi19EEv5LinesyR3Log
	.cfi_startproc
; %bb.0:
	stp	x26, x25, [sp, #-80]!           ; 16-byte Folded Spill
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
	.cfi_offset w25, -72
	.cfi_offset w26, -80
	mov	x20, x2
	mov	x19, x1
	mov	x21, x0
	mov	x24, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	w22, #1280                      ; =0x500
	mov	x26, x1
	mov	x23, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	b	LBB58_2
LBB58_1:                                ;   in Loop: Header=BB58_2 Depth=1
	add	x8, x26, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #16]
	; InlineAsm Start
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x26, #1
	add	x26, x9, x26, lsr #32
	; InlineAsm End
	mov	x9, x24
	; InlineAsm Start
Ltmp93:
	ldapr	x10, [x26]
	add	x9, x9, #1
	cmp	x10, x8
	b.ne	Ltmp93
	; InlineAsm End
	cmp	x9, #1
	cinc	w25, w25, eq
	add	x23, x10, x23
	mov	x26, x8
	sub	x22, x22, #1
	cbz	w22, LBB58_4
LBB58_2:                                ; =>This Inner Loop Header: Depth=1
	cmp	w22, #1024
	b.ne	LBB58_1
; %bb.3:                                ;   in Loop: Header=BB58_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w25, #0                         ; =0x0
	b	LBB58_1
LBB58_4:
	mov	x21, x0
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	sub	x8, x0, x21
	scvtf	d0, x8, #10
	str	d0, [x20, #16]
	str	w25, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x23, x8, lsr #1
	b.ne	LBB58_7
; %bb.5:
	cbnz	x22, LBB58_8
; %bb.6:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
	ret
LBB58_7:
Lloh264:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh265:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh266:
	adrp	x1, l_.str@PAGE
Lloh267:
	add	x1, x1, l_.str@PAGEOFF
Lloh268:
	adrp	x3, l_.str.12@PAGE
Lloh269:
	add	x3, x3, l_.str.12@PAGEOFF
	mov	w2, #117                        ; =0x75
	bl	___assert_rtn
LBB58_8:
Lloh270:
	adrp	x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGE
Lloh271:
	add	x0, x0, l___func__._Z6readerILi0EEv5LinesyR3Log@PAGEOFF
Lloh272:
	adrp	x1, l_.str@PAGE
Lloh273:
	add	x1, x1, l_.str@PAGEOFF
Lloh274:
	adrp	x3, l_.str.13@PAGE
Lloh275:
	add	x3, x3, l_.str.13@PAGEOFF
	mov	w2, #118                        ; =0x76
	bl	___assert_rtn
	.loh AdrpAdd	Lloh268, Lloh269
	.loh AdrpAdd	Lloh266, Lloh267
	.loh AdrpAdd	Lloh264, Lloh265
	.loh AdrpAdd	Lloh274, Lloh275
	.loh AdrpAdd	Lloh272, Lloh273
	.loh AdrpAdd	Lloh270, Lloh271
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev ; -- Begin function _ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.globl	__ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.weak_def_can_be_hidden	__ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.p2align	2
__ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev: ; @_ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
Lloh276:
	adrp	x0, l_.str.5@PAGE
Lloh277:
	add	x0, x0, l_.str.5@PAGEOFF
	bl	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.loh AdrpAdd	Lloh276, Lloh277
	.cfi_endproc
                                        ; -- End function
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
Ltmp62:
	mov	x1, x20
	bl	__ZNSt12length_errorC1B9nqe210106EPKc
Ltmp63:
; %bb.1:
Lloh278:
	adrp	x1, __ZTISt12length_error@GOTPAGE
Lloh279:
	ldr	x1, [x1, __ZTISt12length_error@GOTPAGEOFF]
Lloh280:
	adrp	x2, __ZNSt12length_errorD1Ev@GOTPAGE
Lloh281:
	ldr	x2, [x2, __ZNSt12length_errorD1Ev@GOTPAGEOFF]
	mov	x0, x19
	bl	___cxa_throw
LBB60_2:
Ltmp64:
	mov	x20, x0
	mov	x0, x19
	bl	___cxa_free_exception
	mov	x0, x20
	bl	__Unwind_Resume
	.loh AdrpLdrGot	Lloh280, Lloh281
	.loh AdrpLdrGot	Lloh278, Lloh279
Lfunc_end1:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table60:
Lexception1:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end1-Lcst_begin1
Lcst_begin1:
	.uleb128 Lfunc_begin1-Lfunc_begin1      ; >> Call Site 1 <<
	.uleb128 Ltmp62-Lfunc_begin1            ;   Call between Lfunc_begin1 and Ltmp62
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp62-Lfunc_begin1            ; >> Call Site 2 <<
	.uleb128 Ltmp63-Ltmp62                  ;   Call between Ltmp62 and Ltmp63
	.uleb128 Ltmp64-Lfunc_begin1            ;     jumps to Ltmp64
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp63-Lfunc_begin1            ; >> Call Site 3 <<
	.uleb128 Lfunc_end1-Ltmp63              ;   Call between Ltmp63 and Lfunc_end1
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
Lloh282:
	adrp	x8, __ZTVSt12length_error@GOTPAGE
Lloh283:
	ldr	x8, [x8, __ZTVSt12length_error@GOTPAGEOFF]
	add	x8, x8, #16
	str	x8, [x0]
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
	.loh AdrpLdrGot	Lloh282, Lloh283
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
Lloh284:
	adrp	x1, __ZTISt20bad_array_new_length@GOTPAGE
Lloh285:
	ldr	x1, [x1, __ZTISt20bad_array_new_length@GOTPAGEOFF]
Lloh286:
	adrp	x2, __ZNSt20bad_array_new_lengthD1Ev@GOTPAGE
Lloh287:
	ldr	x2, [x2, __ZNSt20bad_array_new_lengthD1Ev@GOTPAGEOFF]
	bl	___cxa_throw
	.loh AdrpLdrGot	Lloh286, Lloh287
	.loh AdrpLdrGot	Lloh284, Lloh285
	.cfi_endproc
                                        ; -- End function
	.private_extern	__ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev ; -- Begin function _ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.globl	__ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.weak_def_can_be_hidden	__ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.p2align	2
__ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev: ; @_ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
	.cfi_startproc
; %bb.0:
	stp	x29, x30, [sp, #-16]!           ; 16-byte Folded Spill
	mov	x29, sp
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
Lloh288:
	adrp	x0, l_.str.5@PAGE
Lloh289:
	add	x0, x0, l_.str.5@PAGEOFF
	bl	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.loh AdrpAdd	Lloh288, Lloh289
	.cfi_endproc
                                        ; -- End function
	.section	__TEXT,__literal16,16byte_literals
	.p2align	4, 0x0                          ; -- Begin function _ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
lCPI64_0:
	.quad	64                              ; 0x40
	.quad	32                              ; 0x20
lCPI64_1:
	.quad	4294967296                      ; 0x100000000
	.quad	0                               ; 0x0
	.section	__TEXT,__text,regular,pure_instructions
	.private_extern	__ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
	.globl	__ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
	.weak_def_can_be_hidden	__ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
	.p2align	2
__ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE: ; @_ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
	.cfi_startproc
; %bb.0:
	ldp	x8, x0, [x2]
	subs	x8, x0, x8
	b.eq	LBB64_14
; %bb.1:
	sub	sp, sp, #96
	stp	x20, x19, [sp, #64]             ; 16-byte Folded Spill
	stp	x29, x30, [sp, #80]             ; 16-byte Folded Spill
	add	x29, sp, #80
	.cfi_def_cfa w29, 16
	.cfi_offset w30, -8
	.cfi_offset w29, -16
	.cfi_offset w19, -24
	.cfi_offset w20, -32
	add	x19, x8, #1
	cbz	x19, LBB64_7
; %bb.2:
	clz	x8, x19
	lsl	x9, x19, x8
	tst	x9, #0x7fffffffffffffff
	mov	w9, #63                         ; =0x3f
	cinc	x9, x9, ne
	sub	x10, x9, x8
	stp	x1, x10, [sp]
	add	x8, x10, #31
	lsr	x9, x8, #5
	udiv	w8, w10, w9
	stp	x8, x9, [sp, #16]
	mov	x11, #-1                        ; =0xffffffffffffffff
	lsl	x11, x11, x8
	and	x11, x11, #0x100000000
	cmp	w8, #64
	csel	x11, x11, xzr, lo
	str	x11, [sp, #40]
	eor	x12, x11, #0x100000000
	udiv	x11, x11, x9
	cmp	x12, x11
	b.ls	LBB64_5
; %bb.3:
	add	x9, x9, #1
	and	w8, w10, #0xff
	and	w11, w9, #0xff
	udiv	w8, w8, w11
	stp	x8, x9, [sp, #16]
	cmp	w8, #63
	b.hi	LBB64_8
; %bb.4:
	mov	x11, #-1                        ; =0xffffffffffffffff
	lsl	x11, x11, x8
	and	x11, x11, #0x100000000
	str	x11, [sp, #40]
LBB64_5:
	and	w11, w9, #0xff
	and	w10, w10, #0xff
	udiv	w12, w10, w11
	msub	w10, w12, w11, w10
	sub	x9, x9, x10
	str	x9, [sp, #32]
	mov	x20, x2
	cmp	x8, #63
	b.hs	LBB64_9
; %bb.6:
	add	x9, x8, #1
	mov	w10, #-2147483648               ; =0x80000000
	lsr	x10, x10, x8
	lsl	x9, x10, x9
	str	x9, [sp, #48]
	neg	w9, w8
	mov	w10, #-1                        ; =0xffffffff
	lsr	w9, w10, w9
	cmp	x8, #0
	csel	w9, wzr, w9, eq
	str	w9, [sp, #56]
	mvn	w9, w8
	lsr	w9, w10, w9
	cmp	x8, #31
	csinv	w8, w9, wzr, lo
	b	LBB64_10
LBB64_7:
	str	x1, [sp]
Lloh290:
	adrp	x8, lCPI64_0@PAGE
Lloh291:
	ldr	q0, [x8, lCPI64_0@PAGEOFF]
	stur	q0, [sp, #8]
	mov	w8, #2                          ; =0x2
	dup.2d	v0, x8
	stur	q0, [sp, #24]
Lloh292:
	adrp	x8, lCPI64_1@PAGE
Lloh293:
	ldr	q0, [x8, lCPI64_1@PAGEOFF]
	stur	q0, [sp, #40]
	movi.2d	v0, #0xffffffffffffffff
	str	d0, [sp, #56]
	mov	x0, sp
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	b	LBB64_13
LBB64_8:
	mov	x20, x2
	msub	w8, w8, w9, w10
	sub	x8, x9, w8, uxtb
	stp	x8, xzr, [sp, #32]
	mov	w8, #64                         ; =0x40
LBB64_9:
	str	xzr, [sp, #48]
	neg	w9, w8
	mov	w8, #-1                         ; =0xffffffff
	lsr	w9, w8, w9
	str	w9, [sp, #56]
LBB64_10:
	str	w8, [sp, #60]
LBB64_11:                               ; =>This Inner Loop Header: Depth=1
	mov	x0, sp
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	cmp	x0, x19
	b.hs	LBB64_11
; %bb.12:
	ldr	x8, [x20]
	add	x0, x8, x0
LBB64_13:
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	add	sp, sp, #96
LBB64_14:
	ret
	.loh AdrpLdr	Lloh292, Lloh293
	.loh AdrpLdr	Lloh290, Lloh291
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
	cbz	x12, LBB65_5
; %bb.1:
	ldr	x13, [x0]
	ldr	x14, [x0, #40]
	ldr	x16, [x0, #16]
	ldr	x15, [x13, #2496]
	cmp	x16, #64
	b.hs	LBB65_7
; %bb.2:
	mov	x8, #0                          ; =0x0
	mov	x17, #0                         ; =0x0
	mov	x1, #3361                       ; =0xd21
	movk	x1, #8402, lsl #16
	movk	x1, #53773, lsl #32
	movk	x1, #3360, lsl #48
	mov	w2, #624                        ; =0x270
LBB65_3:                                ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB65_3
; %bb.4:                                ;   in Loop: Header=BB65_3 Depth=1
	lsl	x8, x8, x16
	ldr	w4, [x0, #56]
	and	w3, w4, w3
	add	x8, x8, x3
	add	x17, x17, #1
	cmp	x17, x12
	b.ne	LBB65_3
	b	LBB65_11
LBB65_5:
	mov	x8, #0                          ; =0x0
	ldr	x14, [x0, #24]
	cmp	x12, x14
	b.lo	LBB65_12
LBB65_6:
	mov	x0, x8
	ret
LBB65_7:
	mov	x8, #0                          ; =0x0
	mov	x16, #3361                      ; =0xd21
	movk	x16, #8402, lsl #16
	movk	x16, #53773, lsl #32
	movk	x16, #3360, lsl #48
	mov	w17, #624                       ; =0x270
LBB65_8:                                ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB65_8
; %bb.9:                                ;   in Loop: Header=BB65_8 Depth=1
	add	x8, x8, #1
	cmp	x8, x12
	b.ne	LBB65_8
; %bb.10:
	ldr	w8, [x0, #56]
	and	w8, w8, w1
LBB65_11:
	str	x15, [x13, #2496]
	ldr	x14, [x0, #24]
	cmp	x12, x14
	b.hs	LBB65_6
LBB65_12:
	ldr	x13, [x0]
	ldr	x15, [x0, #48]
	ldr	x17, [x0, #16]
	ldr	x16, [x13, #2496]
	cmp	x17, #63
	b.hs	LBB65_17
; %bb.13:
	add	x17, x17, #1
	mov	x1, #3361                       ; =0xd21
	movk	x1, #8402, lsl #16
	movk	x1, #53773, lsl #32
	movk	x1, #3360, lsl #48
	mov	w2, #624                        ; =0x270
LBB65_14:                               ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB65_14
; %bb.15:                               ;   in Loop: Header=BB65_14 Depth=1
	lsl	x8, x8, x17
	ldr	w4, [x0, #60]
	and	w3, w4, w3
	add	x8, x8, x3
	add	x12, x12, #1
	cmp	x12, x14
	b.ne	LBB65_14
; %bb.16:
	str	x16, [x13, #2496]
	mov	x0, x8
	ret
LBB65_17:
	mov	x8, #3361                       ; =0xd21
	movk	x8, #8402, lsl #16
	movk	x8, #53773, lsl #32
	movk	x8, #3360, lsl #48
	mov	w17, #624                       ; =0x270
LBB65_18:                               ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB65_18
; %bb.19:                               ;   in Loop: Header=BB65_18 Depth=1
	add	x12, x12, #1
	cmp	x12, x14
	b.ne	LBB65_18
; %bb.20:
	ldr	w8, [x0, #60]
	and	w8, w8, w1
	str	x16, [x13, #2496]
	mov	x0, x8
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function _ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_1EEEEEPvS9_
__ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_1EEEEEPvS9_: ; @"_ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_1EEEEEPvS9_"
Lfunc_begin2:
	.cfi_startproc
	.cfi_personality 155, ___gxx_personality_v0
	.cfi_lsda 16, Lexception2
; %bb.0:
	sub	sp, sp, #112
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
	mov	x19, x0
	str	x0, [sp, #8]
Ltmp65:
	bl	__ZNSt3__119__thread_local_dataEv
Ltmp66:
; %bb.1:
	ldr	x1, [x19]
	str	xzr, [x19]
	ldr	x0, [x0]
Ltmp67:
	bl	_pthread_setspecific
Ltmp68:
; %bb.2:
	ldr	x8, [x19, #8]
	ldp	x8, x9, [x8]
	cmp	x9, x8
	b.eq	LBB66_6
; %bb.3:
	mov	x21, #0                         ; =0x0
	mov	x20, #0                         ; =0x0
	mov	x22, #0                         ; =0x0
	mov	x23, #0                         ; =0x0
	mov	x24, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x24, #52429
LBB66_4:                                ; =>This Inner Loop Header: Depth=1
	add	x8, x8, x21
	ldp	w9, w8, [x8, #12]
	; InlineAsm Start
	mrs	x10, TPIDR_EL0
	; InlineAsm End
	and	w10, w10, #0xfffff
	ldp	x11, x12, [x19, #16]
	ldr	x11, [x11]
	str	w10, [x11, x22]
	ldr	x10, [x19, #32]
	cmp	w8, #1
	cset	w8, gt
	orr	w8, w8, w9, lsl #1
	ldr	x8, [x10, w8, sxtw #3]
	ldp	q1, q0, [x12]
	stp	q1, q0, [sp, #16]
Ltmp70:
	add	x0, sp, #16
	mov	x1, x20
	blr	x8
Ltmp71:
; %bb.5:                                ;   in Loop: Header=BB66_4 Depth=1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	ldp	x10, x9, [x19, #8]
	ldr	x9, [x9]
	add	x9, x9, x22
	str	w8, [x9, #4]
	add	x23, x23, #1
	ldp	x8, x9, [x10]
	sub	x9, x9, x8
	asr	x9, x9, #2
	mul	x9, x9, x24
	add	x22, x22, #24
	add	x20, x20, #1280
	add	x21, x21, #20
	cmp	x23, x9
	b.lo	LBB66_4
LBB66_6:
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB66_8
; %bb.7:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB66_8:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, #0                          ; =0x0
	ldp	x29, x30, [sp, #96]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #80]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #64]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #48]             ; 16-byte Folded Reload
	add	sp, sp, #112
	ret
LBB66_9:
Ltmp69:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
LBB66_10:
Ltmp72:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
Lfunc_end2:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table66:
Lexception2:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end2-Lcst_begin2
Lcst_begin2:
	.uleb128 Ltmp65-Lfunc_begin2            ; >> Call Site 1 <<
	.uleb128 Ltmp68-Ltmp65                  ;   Call between Ltmp65 and Ltmp68
	.uleb128 Ltmp69-Lfunc_begin2            ;     jumps to Ltmp69
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp70-Lfunc_begin2            ; >> Call Site 2 <<
	.uleb128 Ltmp71-Ltmp70                  ;   Call between Ltmp70 and Ltmp71
	.uleb128 Ltmp72-Lfunc_begin2            ;     jumps to Ltmp72
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp71-Lfunc_begin2            ; >> Call Site 3 <<
	.uleb128 Lfunc_end2-Ltmp71              ;   Call between Ltmp71 and Lfunc_end2
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
Lcst_end2:
	.p2align	2, 0x0
                                        ; -- End function
	.section	__TEXT,__text,regular,pure_instructions
	.p2align	2                               ; -- Begin function _ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev
__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev: ; @"_ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev"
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
	cbz	x19, LBB67_4
; %bb.1:
	mov	x20, x0
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB67_3
; %bb.2:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB67_3:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, x20
LBB67_4:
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
	cbz	x0, LBB68_2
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
LBB68_2:
	mov	x0, x8
	ret
	.cfi_endproc
                                        ; -- End function
	.p2align	2                               ; -- Begin function _ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_2EEEEEPvS9_
__ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_2EEEEEPvS9_: ; @"_ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_2EEEEEPvS9_"
Lfunc_begin3:
	.cfi_startproc
	.cfi_personality 155, ___gxx_personality_v0
	.cfi_lsda 16, Lexception3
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
Ltmp73:
	bl	__ZNSt3__119__thread_local_dataEv
Ltmp74:
; %bb.1:
	ldr	x1, [x19]
	str	xzr, [x19]
	ldr	x0, [x0]
Ltmp75:
	bl	_pthread_setspecific
Ltmp76:
; %bb.2:
	ldr	x8, [x19, #8]
	ldp	x8, x9, [x8]
	cmp	x9, x8
	b.eq	LBB69_6
; %bb.3:
	mov	x21, #0                         ; =0x0
	mov	x20, #0                         ; =0x0
	mov	x22, #0                         ; =0x0
	mov	x3, #0                          ; =0x0
	mov	x23, #0                         ; =0x0
	mov	x24, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x24, #52429
LBB69_4:                                ; =>This Inner Loop Header: Depth=1
	add	x8, x8, x21
	ldpsw	x9, x8, [x8, #4]
	; InlineAsm Start
	mrs	x10, TPIDR_EL0
	; InlineAsm End
	and	w10, w10, #0xfffff
	ldp	x11, x12, [x19, #16]
	ldr	x11, [x11]
	str	w10, [x11, x22]
	ldr	x10, [x19, #32]
	ldr	x9, [x10, x9, lsl #3]
	ldp	x0, x10, [x12, #8]
	add	x1, x10, x8, lsl #3
Ltmp78:
	add	x4, x11, x22
	mov	x2, x20
	blr	x9
Ltmp79:
; %bb.5:                                ;   in Loop: Header=BB69_4 Depth=1
	mov	x3, x0
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	ldp	x10, x9, [x19, #8]
	ldr	x9, [x9]
	add	x9, x9, x22
	str	w8, [x9, #4]
	add	x23, x23, #1
	ldp	x8, x9, [x10]
	sub	x9, x9, x8
	asr	x9, x9, #2
	mul	x9, x9, x24
	add	x22, x22, #24
	add	x20, x20, #1280
	add	x21, x21, #20
	cmp	x23, x9
	b.lo	LBB69_4
LBB69_6:
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB69_8
; %bb.7:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB69_8:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, #0                          ; =0x0
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	add	sp, sp, #80
	ret
LBB69_9:
Ltmp77:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
LBB69_10:
Ltmp80:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
Lfunc_end3:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table69:
Lexception3:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end3-Lcst_begin3
Lcst_begin3:
	.uleb128 Ltmp73-Lfunc_begin3            ; >> Call Site 1 <<
	.uleb128 Ltmp76-Ltmp73                  ;   Call between Ltmp73 and Ltmp76
	.uleb128 Ltmp77-Lfunc_begin3            ;     jumps to Ltmp77
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp78-Lfunc_begin3            ; >> Call Site 2 <<
	.uleb128 Ltmp79-Ltmp78                  ;   Call between Ltmp78 and Ltmp79
	.uleb128 Ltmp80-Lfunc_begin3            ;     jumps to Ltmp80
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp79-Lfunc_begin3            ; >> Call Site 3 <<
	.uleb128 Lfunc_end3-Ltmp79              ;   Call between Ltmp79 and Lfunc_end3
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
Lcst_end3:
	.p2align	2, 0x0
                                        ; -- End function
	.section	__TEXT,__text,regular,pure_instructions
	.p2align	2                               ; -- Begin function _ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev
__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev: ; @"_ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev"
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
	cbz	x19, LBB70_4
; %bb.1:
	mov	x20, x0
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB70_3
; %bb.2:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB70_3:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, x20
LBB70_4:
	ldp	x29, x30, [sp, #16]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp], #32             ; 16-byte Folded Reload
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
Lloh294:
	adrp	x0, l___func__.main@PAGE
Lloh295:
	add	x0, x0, l___func__.main@PAGEOFF
Lloh296:
	adrp	x1, l_.str@PAGE
Lloh297:
	add	x1, x1, l_.str@PAGEOFF
Lloh298:
	adrp	x3, l_.str.1@PAGE
Lloh299:
	add	x3, x3, l_.str.1@PAGEOFF
	mov	w2, #124                        ; =0x7c
	bl	___assert_rtn
	.loh AdrpAdd	Lloh298, Lloh299
	.loh AdrpAdd	Lloh296, Lloh297
	.loh AdrpAdd	Lloh294, Lloh295
	.cfi_endproc
                                        ; -- End function
	.section	__TEXT,__cstring,cstring_literals
l___func__.main:                        ; @__func__.main
	.asciz	"main"

l_.str:                                 ; @.str
	.asciz	"cadence.cc"

l_.str.1:                               ; @.str.1
	.asciz	"argc==3"

	.section	__TEXT,__const
	.p2align	2, 0x0                          ; @_ZL7clients
__ZL7clients:
	.long	1                               ; 0x1
	.long	3                               ; 0x3
	.long	5                               ; 0x5
	.long	7                               ; 0x7
	.long	9                               ; 0x9
	.long	11                              ; 0xb
	.long	13                              ; 0xd
	.long	17                              ; 0x11
	.long	19                              ; 0x13

	.p2align	2, 0x0                          ; @_ZL7servers
__ZL7servers:
	.long	0                               ; 0x0
	.long	2                               ; 0x2
	.long	3                               ; 0x3

	.section	__DATA,__const
	.p2align	3, 0x0                          ; @__const.main.watchers
l___const.main.watchers:
	.quad	__Z8observerILi0ELi0EEyPyS0_yyR3Log
	.quad	__Z8observerILi5ELi0EEyPyS0_yyR3Log
	.quad	__Z8observerILi10ELi0EEyPyS0_yyR3Log
	.quad	__Z8observerILi48ELi0EEyPyS0_yyR3Log
	.quad	__Z8observerILi64ELi0EEyPyS0_yyR3Log
	.quad	__Z8observerILi80ELi0EEyPyS0_yyR3Log
	.quad	__Z8observerILi0ELi1EEyPyS0_yyR3Log
	.quad	__Z8observerILi5ELi1EEyPyS0_yyR3Log
	.quad	__Z8observerILi10ELi1EEyPyS0_yyR3Log
	.quad	__Z8observerILi48ELi1EEyPyS0_yyR3Log
	.quad	__Z8observerILi64ELi1EEyPyS0_yyR3Log
	.quad	__Z8observerILi80ELi1EEyPyS0_yyR3Log
	.quad	__Z8observerILi0ELi2EEyPyS0_yyR3Log
	.quad	__Z8observerILi5ELi2EEyPyS0_yyR3Log
	.quad	__Z8observerILi10ELi2EEyPyS0_yyR3Log
	.quad	__Z8observerILi48ELi2EEyPyS0_yyR3Log
	.quad	__Z8observerILi64ELi2EEyPyS0_yyR3Log
	.quad	__Z8observerILi80ELi2EEyPyS0_yyR3Log
	.quad	__Z8observerILi0ELi3EEyPyS0_yyR3Log
	.quad	__Z8observerILi5ELi3EEyPyS0_yyR3Log
	.quad	__Z8observerILi10ELi3EEyPyS0_yyR3Log
	.quad	__Z8observerILi48ELi3EEyPyS0_yyR3Log
	.quad	__Z8observerILi64ELi3EEyPyS0_yyR3Log
	.quad	__Z8observerILi80ELi3EEyPyS0_yyR3Log
	.quad	__Z8observerILi0ELi4EEyPyS0_yyR3Log
	.quad	__Z8observerILi5ELi4EEyPyS0_yyR3Log
	.quad	__Z8observerILi10ELi4EEyPyS0_yyR3Log
	.quad	__Z8observerILi48ELi4EEyPyS0_yyR3Log
	.quad	__Z8observerILi64ELi4EEyPyS0_yyR3Log
	.quad	__Z8observerILi80ELi4EEyPyS0_yyR3Log

	.p2align	3, 0x0                          ; @__const.main.reply
l___const.main.reply:
	.quad	__Z6workerILi0ELb0EEv5Linesy
	.quad	__Z6workerILi0ELb1EEv5Linesy
	.quad	__Z6workerILi1ELb0EEv5Linesy
	.quad	__Z6workerILi1ELb1EEv5Linesy
	.quad	__Z6workerILi2ELb0EEv5Linesy
	.quad	__Z6workerILi2ELb1EEv5Linesy
	.quad	__Z6workerILi3ELb0EEv5Linesy
	.quad	__Z6workerILi3ELb1EEv5Linesy

	.p2align	3, 0x0                          ; @__const.main.request
l___const.main.request:
	.quad	__Z6readerILi0EEv5LinesyR3Log
	.quad	__Z6readerILi1EEv5LinesyR3Log
	.quad	__Z6readerILi2EEv5LinesyR3Log
	.quad	__Z6readerILi3EEv5LinesyR3Log
	.quad	__Z6readerILi4EEv5LinesyR3Log
	.quad	__Z6readerILi5EEv5LinesyR3Log
	.quad	__Z6readerILi6EEv5LinesyR3Log
	.quad	__Z6readerILi7EEv5LinesyR3Log
	.quad	__Z6readerILi8EEv5LinesyR3Log
	.quad	__Z6readerILi9EEv5LinesyR3Log
	.quad	__Z6readerILi10EEv5LinesyR3Log
	.quad	__Z6readerILi11EEv5LinesyR3Log
	.quad	__Z6readerILi12EEv5LinesyR3Log
	.quad	__Z6readerILi13EEv5LinesyR3Log
	.quad	__Z6readerILi14EEv5LinesyR3Log
	.quad	__Z6readerILi15EEv5LinesyR3Log
	.quad	__Z6readerILi16EEv5LinesyR3Log
	.quad	__Z6readerILi17EEv5LinesyR3Log
	.quad	__Z6readerILi18EEv5LinesyR3Log
	.quad	__Z6readerILi19EEv5LinesyR3Log

	.section	__TEXT,__cstring,cstring_literals
l_.str.2:                               ; @.str.2
	.asciz	"*line.payload==jobs.size()*steps&&*line.req==*line.payload&&*line.go==*line.req"

l_.str.3:                               ; @.str.3
	.asciz	"seed,trial,op,lag,offset,writer,reader,ns,first,coverage,a0,a1,b0,b1,c0,c1"

l_.str.4:                               ; @.str.4
	.asciz	"%u,%d,%s,%d,%d,%d,%d,%.5f,%.5f,%.5f,%u,%u,%u,%u,%u,%u\n"

	.section	__DATA,__const
	.p2align	3, 0x0                          ; @_ZL3ops
__ZL3ops:
	.quad	l_.str.6
	.quad	l_.str.7
	.quad	l_.str.8
	.quad	l_.str.9
	.quad	l_.str.10

	.section	__TEXT,__const
	.p2align	2, 0x0                          ; @_ZL3lag
__ZL3lag:
	.long	0                               ; 0x0
	.long	5                               ; 0x5
	.long	10                              ; 0xa
	.long	48                              ; 0x30
	.long	64                              ; 0x40
	.long	80                              ; 0x50

.zerofill __DATA,__bss,__ZL4room,65536,14 ; @_ZL4room
	.section	__TEXT,__cstring,cstring_literals
l_.str.5:                               ; @.str.5
	.asciz	"vector"

l_.str.6:                               ; @.str.6
	.asciz	"nop"

l_.str.7:                               ; @.str.7
	.asciz	"load"

l_.str.8:                               ; @.str.8
	.asciz	"pld1"

l_.str.9:                               ; @.str.9
	.asciz	"pld2"

l_.str.10:                              ; @.str.10
	.asciz	"pst1"

l___func__._Z8observerILi0ELi0EEyPyS0_yyR3Log: ; @__func__._Z8observerILi0ELi0EEyPyS0_yyR3Log
	.asciz	"observer"

l_.str.11:                              ; @.str.11
	.asciz	"acc==0"

l___func__._Z6readerILi0EEv5LinesyR3Log: ; @__func__._Z6readerILi0EEv5LinesyR3Log
	.asciz	"reader"

l_.str.12:                              ; @.str.12
	.asciz	"checksum==U(steps)*(2*start+steps+1)/2"

l_.str.13:                              ; @.str.13
	.asciz	"last==start+steps"

l_.str.14:                              ; @.str.14
	.asciz	"thread constructor failed"

.subsections_via_symbols
