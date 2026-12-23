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
	sub	sp, sp, #3216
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
	b.ne	LBB0_81
; %bb.1:
	mov	x20, x1
	add	x27, sp, #632
	ldr	x0, [x1, #8]
	bl	_atoi
	mov	x26, x0
	ldr	x0, [x20, #16]
	bl	_atoi
	str	w0, [sp, #172]                  ; 4-byte Folded Spill
	mov	w8, #1                          ; =0x1
	mov	w9, #35173                      ; =0x8965
	movk	w9, #27655, lsl #16
	add	x10, sp, #664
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
	ldr	w13, [sp, #668]
	ldr	w14, [sp, #672]
	and	w9, w13, #0x7ffffffe
	orr	w8, w9, w8
	ldr	w9, [sp, #2252]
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
	ldr	w13, [sp, #2256]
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
	str	w15, [sp, #664]
	str	w17, [sp, #668]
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
	str	x16, [sp, #632]
	str	x15, [sp, #640]
	and	w14, w14, #0x80000000
	ldr	w15, [sp, #676]
	ldr	w16, [sp, #680]
	and	w17, w15, #0x7ffffffe
	orr	w14, w17, w14
	ldr	w17, [sp, #2260]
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
	ldr	w16, [sp, #2264]
	csel	w12, w12, wzr, ne
	eor	w12, w12, w16
	eor	w12, w12, w15, lsr #1
	str	w14, [sp, #672]
	str	w12, [sp, #676]
	eor	w12, w12, w12, lsr #11
	mov	w14, #4                         ; =0x4
	str	x14, [sp, #3160]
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
	str	x17, [sp, #648]
	str	x8, [sp, #656]
	str	xzr, [sp, #616]
	str	xzr, [sp, #608]
	str	xzr, [sp, #624]
	ldr	w8, [sp, #172]                  ; 4-byte Folded Reload
	cbz	w8, LBB0_48
; %bb.4:
	str	x26, [sp, #136]                 ; 8-byte Folded Spill
	mov	w25, #0                         ; =0x0
	mov	x26, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x26, #3276, lsl #48
Lloh2:
	adrp	x8, lCPI0_0@PAGE
Lloh3:
	ldr	q0, [x8, lCPI0_0@PAGEOFF]
	str	q0, [sp, #144]                  ; 16-byte Folded Spill
	b	LBB0_6
LBB0_5:                                 ;   in Loop: Header=BB0_6 Depth=1
	add	w25, w25, #1
	ldr	w8, [sp, #172]                  ; 4-byte Folded Reload
	cmp	w25, w8
	b.eq	LBB0_42
LBB0_6:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB0_8 Depth 2
                                        ;       Child Loop BB0_10 Depth 3
                                        ;         Child Loop BB0_13 Depth 4
                                        ;     Child Loop BB0_37 Depth 2
	mov	x10, #0                         ; =0x0
	ldr	x28, [sp, #616]
	ldr	x8, [sp, #608]
	sub	x8, x28, x8
	asr	x8, x8, #2
	mov	x9, #-3689348814741910324       ; =0xcccccccccccccccc
	movk	x9, #52429
	mul	x8, x8, x9
	str	x8, [sp, #176]                  ; 8-byte Folded Spill
	str	w25, [sp, #204]                 ; 4-byte Folded Spill
	b	LBB0_8
LBB0_7:                                 ;   in Loop: Header=BB0_8 Depth=2
	ldr	x10, [sp, #184]                 ; 8-byte Folded Reload
	add	x10, x10, #4
	cmp	x10, #24
	b.eq	LBB0_33
LBB0_8:                                 ;   Parent Loop BB0_6 Depth=1
                                        ; =>  This Loop Header: Depth=2
                                        ;       Child Loop BB0_10 Depth 3
                                        ;         Child Loop BB0_13 Depth 4
	mov	x9, #0                          ; =0x0
Lloh4:
	adrp	x8, __ZL7clients@PAGE
Lloh5:
	add	x8, x8, __ZL7clients@PAGEOFF
	str	x10, [sp, #184]                 ; 8-byte Folded Spill
	ldr	w20, [x8, x10]
	b	LBB0_10
LBB0_9:                                 ;   in Loop: Header=BB0_10 Depth=3
	ldr	x9, [sp, #192]                  ; 8-byte Folded Reload
	add	x9, x9, #4
	cmp	x9, #16
	b.eq	LBB0_7
LBB0_10:                                ;   Parent Loop BB0_6 Depth=1
                                        ;     Parent Loop BB0_8 Depth=2
                                        ; =>    This Loop Header: Depth=3
                                        ;         Child Loop BB0_13 Depth 4
	mov	w27, #0                         ; =0x0
Lloh6:
	adrp	x8, __ZL7servers@PAGE
Lloh7:
	add	x8, x8, __ZL7servers@PAGEOFF
	str	x9, [sp, #192]                  ; 8-byte Folded Spill
	ldr	w24, [x8, x9]
	b	LBB0_13
LBB0_11:                                ;   in Loop: Header=BB0_13 Depth=4
	ldr	w8, [sp, #204]                  ; 4-byte Folded Reload
	stp	w8, w27, [x25]
	mov	w9, #16                         ; =0x10
	stp	w9, w24, [x25, #8]
	add	x28, x25, #20
	str	w20, [x25, #16]
	mov	x25, x8
LBB0_12:                                ;   in Loop: Header=BB0_13 Depth=4
	str	x28, [sp, #616]
	add	w27, w27, #1
	cmp	w27, #30
	b.eq	LBB0_9
LBB0_13:                                ;   Parent Loop BB0_6 Depth=1
                                        ;     Parent Loop BB0_8 Depth=2
                                        ;       Parent Loop BB0_10 Depth=3
                                        ; =>      This Inner Loop Header: Depth=4
	ldr	x19, [sp, #624]
	cmp	x28, x19
	b.hs	LBB0_15
; %bb.14:                               ;   in Loop: Header=BB0_13 Depth=4
	stp	w25, w27, [x28]
	mov	w8, #1                          ; =0x1
	stp	w8, w24, [x28, #8]
	add	x26, x28, #20
	str	w20, [x28, #16]
	mov	x28, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x28, #52429
	b	LBB0_20
LBB0_15:                                ;   in Loop: Header=BB0_13 Depth=4
	ldr	x21, [sp, #608]
	sub	x22, x28, x21
	asr	x8, x22, #2
	mov	x28, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x28, #52429
	mov	x9, #1                          ; =0x1
	madd	x8, x8, x28, x9
	cmp	x8, x26
	b.hi	LBB0_40
; %bb.16:                               ;   in Loop: Header=BB0_13 Depth=4
	sub	x9, x19, x21
	asr	x9, x9, #2
	mul	x9, x9, x28
	lsl	x10, x9, #1
	cmp	x10, x8
	csel	x8, x10, x8, hi
	mov	x10, #7378697629483820646       ; =0x6666666666666666
	movk	x10, #1638, lsl #48
	cmp	x9, x10
	csel	x19, x8, x26, lo
	cmp	x19, x26
	b.hi	LBB0_41
; %bb.17:                               ;   in Loop: Header=BB0_13 Depth=4
	add	x8, x19, x19, lsl #2
	lsl	x0, x8, #2
Ltmp0:
	bl	__Znwm
Ltmp1:
; %bb.18:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x23, x0
	add	x8, x0, x22
	stp	w25, w27, [x8]
	mov	w9, #20                         ; =0x14
	madd	x19, x19, x9, x0
	mov	w9, #1                          ; =0x1
	stp	w9, w24, [x8, #8]
	add	x26, x8, #20
	str	w20, [x8, #16]
	mov	x1, x21
	mov	x2, x22
	bl	_memcpy
	str	x23, [sp, #608]
	str	x26, [sp, #616]
	str	x19, [sp, #624]
	cbz	x21, LBB0_20
; %bb.19:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x0, x21
	bl	__ZdlPv
	ldr	x19, [sp, #624]
LBB0_20:                                ;   in Loop: Header=BB0_13 Depth=4
	str	x26, [sp, #616]
	cmp	x26, x19
	b.hs	LBB0_22
; %bb.21:                               ;   in Loop: Header=BB0_13 Depth=4
	stp	w25, w27, [x26]
	mov	w8, #8                          ; =0x8
	stp	w8, w24, [x26, #8]
	add	x25, x26, #20
	str	w20, [x26, #16]
	mov	x26, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x26, #3276, lsl #48
	b	LBB0_27
LBB0_22:                                ;   in Loop: Header=BB0_13 Depth=4
	ldr	x21, [sp, #608]
	sub	x22, x26, x21
	asr	x8, x22, #2
	mov	x9, #1                          ; =0x1
	madd	x8, x8, x28, x9
	mov	x26, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x26, #3276, lsl #48
	cmp	x8, x26
	b.hi	LBB0_40
; %bb.23:                               ;   in Loop: Header=BB0_13 Depth=4
	sub	x9, x19, x21
	asr	x9, x9, #2
	mul	x9, x9, x28
	lsl	x10, x9, #1
	cmp	x10, x8
	csel	x8, x10, x8, hi
	mov	x10, #7378697629483820646       ; =0x6666666666666666
	movk	x10, #1638, lsl #48
	cmp	x9, x10
	csel	x19, x8, x26, lo
	cmp	x19, x26
	b.hi	LBB0_41
; %bb.24:                               ;   in Loop: Header=BB0_13 Depth=4
	add	x8, x19, x19, lsl #2
	lsl	x0, x8, #2
Ltmp2:
	bl	__Znwm
Ltmp3:
; %bb.25:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x23, x0
	add	x8, x0, x22
	stp	w25, w27, [x8]
	mov	w9, #20                         ; =0x14
	madd	x19, x19, x9, x0
	mov	w9, #8                          ; =0x8
	stp	w9, w24, [x8, #8]
	add	x25, x8, #20
	str	w20, [x8, #16]
	mov	x1, x21
	mov	x2, x22
	bl	_memcpy
	str	x23, [sp, #608]
	str	x25, [sp, #616]
	str	x19, [sp, #624]
	cbz	x21, LBB0_27
; %bb.26:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x0, x21
	bl	__ZdlPv
	ldr	x19, [sp, #624]
LBB0_27:                                ;   in Loop: Header=BB0_13 Depth=4
	str	x25, [sp, #616]
	cmp	x25, x19
	b.lo	LBB0_11
; %bb.28:                               ;   in Loop: Header=BB0_13 Depth=4
	ldr	x21, [sp, #608]
	sub	x22, x25, x21
	asr	x8, x22, #2
	mov	x9, #1                          ; =0x1
	madd	x8, x8, x28, x9
	cmp	x8, x26
	ldr	w25, [sp, #204]                 ; 4-byte Folded Reload
	b.hi	LBB0_40
; %bb.29:                               ;   in Loop: Header=BB0_13 Depth=4
	sub	x9, x19, x21
	asr	x9, x9, #2
	mul	x9, x9, x28
	lsl	x10, x9, #1
	cmp	x10, x8
	csel	x8, x10, x8, hi
	mov	x10, #7378697629483820646       ; =0x6666666666666666
	movk	x10, #1638, lsl #48
	cmp	x9, x10
	csel	x19, x8, x26, lo
	cmp	x19, x26
	b.hi	LBB0_41
; %bb.30:                               ;   in Loop: Header=BB0_13 Depth=4
	add	x8, x19, x19, lsl #2
	lsl	x0, x8, #2
Ltmp4:
	bl	__Znwm
Ltmp5:
; %bb.31:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x23, x0
	add	x8, x0, x22
	stp	w25, w27, [x8]
	mov	w9, #20                         ; =0x14
	madd	x19, x19, x9, x0
	mov	w9, #16                         ; =0x10
	stp	w9, w24, [x8, #8]
	add	x28, x8, #20
	str	w20, [x8, #16]
	mov	x1, x21
	mov	x2, x22
	bl	_memcpy
	str	x23, [sp, #608]
	str	x28, [sp, #616]
	str	x19, [sp, #624]
	cbz	x21, LBB0_12
; %bb.32:                               ;   in Loop: Header=BB0_13 Depth=4
	mov	x0, x21
	bl	__ZdlPv
	b	LBB0_12
LBB0_33:                                ;   in Loop: Header=BB0_6 Depth=1
	ldr	x8, [sp, #608]
	mov	w9, #20                         ; =0x14
	ldr	x10, [sp, #176]                 ; 8-byte Folded Reload
	smaddl	x19, w10, w9, x8
	sub	x8, x28, x19
	cmp	x8, #21
	b.lt	LBB0_5
; %bb.34:                               ;   in Loop: Header=BB0_6 Depth=1
	ldr	q0, [sp, #144]                  ; 16-byte Folded Reload
	str	q0, [sp, #320]
	sub	x20, x28, #20
	cmp	x20, x19
	mov	x9, #-3689348814741910324       ; =0xcccccccccccccccc
	movk	x9, #52429
	b.ls	LBB0_5
; %bb.35:                               ;   in Loop: Header=BB0_6 Depth=1
	umulh	x8, x8, x9
	lsr	x8, x8, #4
	sub	x21, x8, #1
	mov	x22, x19
	b	LBB0_37
LBB0_36:                                ;   in Loop: Header=BB0_37 Depth=2
	add	x22, x22, #20
	sub	x21, x21, #1
	add	x19, x19, #20
	cmp	x22, x20
	b.hs	LBB0_5
LBB0_37:                                ;   Parent Loop BB0_6 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	stp	xzr, x21, [sp, #256]
Ltmp12:
	add	x0, sp, #320
	add	x1, sp, #664
	add	x2, sp, #256
	bl	__ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
Ltmp13:
; %bb.38:                               ;   in Loop: Header=BB0_37 Depth=2
	cbz	x0, LBB0_36
; %bb.39:                               ;   in Loop: Header=BB0_37 Depth=2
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
	b	LBB0_36
LBB0_40:
Ltmp9:
	bl	__ZNSt3__16vectorI4CaseNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
Ltmp10:
	b	LBB0_85
LBB0_41:
Ltmp7:
	bl	__ZSt28__throw_bad_array_new_lengthB9nqe210106v
Ltmp8:
	b	LBB0_85
LBB0_42:
	ldr	x8, [sp, #616]
	ldr	x9, [sp, #608]
	subs	x8, x8, x9
	ldr	x26, [sp, #136]                 ; 8-byte Folded Reload
	add	x27, sp, #632
	b.eq	LBB0_48
; %bb.43:
	asr	x8, x8, #2
	mov	x9, #-3689348814741910324       ; =0xcccccccccccccccc
	movk	x9, #52429
	mul	x19, x8, x9
	mov	x8, #-6148914691236517206       ; =0xaaaaaaaaaaaaaaaa
	movk	x8, #43691
	movk	x8, #2730, lsl #48
	cmp	x19, x8
	b.hs	LBB0_84
; %bb.44:
	add	x8, x19, x19, lsl #1
	lsl	x21, x8, #3
Ltmp15:
	mov	x0, x21
	bl	__Znwm
Ltmp16:
; %bb.45:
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
Ltmp17:
	mov	x0, x21
	bl	__Znwm
Ltmp18:
; %bb.46:
	mov	x23, x0
	mov	w8, #24                         ; =0x18
	madd	x8, x19, x8, x0
	str	x0, [sp, #584]
	str	x8, [sp, #600]
	sub	x8, x22, x24
	add	x22, x8, #24
	mov	x1, x22
	bl	_bzero
	add	x8, x23, x22
	str	x8, [sp, #592]
Ltmp20:
	mov	x0, x21
	bl	__Znwm
Ltmp21:
; %bb.47:
	mov	x21, x0
	mov	w8, #24                         ; =0x18
	madd	x8, x19, x8, x0
	str	x0, [sp, #560]
	str	x8, [sp, #576]
	mov	x1, x22
	bl	_bzero
	add	x8, x21, x22
	str	x8, [sp, #568]
	b	LBB0_49
LBB0_48:
	mov	x20, #0                         ; =0x0
	str	xzr, [sp, #592]
	str	xzr, [sp, #584]
	str	xzr, [sp, #600]
	str	xzr, [sp, #568]
	str	xzr, [sp, #560]
	str	xzr, [sp, #576]
LBB0_49:
Lloh8:
	adrp	x8, l___const.main.watchers@PAGE
Lloh9:
	add	x8, x8, l___const.main.watchers@PAGEOFF
	ldp	q0, q1, [x8, #192]
	stp	q0, q1, [sp, #512]
	ldr	q0, [x8, #224]
	str	q0, [sp, #544]
	ldp	q0, q1, [x8, #128]
	stp	q0, q1, [sp, #448]
	ldp	q1, q0, [x8, #160]
	stp	q1, q0, [sp, #480]
	ldp	q0, q1, [x8, #64]
	stp	q0, q1, [sp, #384]
	ldp	q1, q0, [x8, #96]
	stp	q1, q0, [sp, #416]
	ldp	q0, q1, [x8]
	stp	q0, q1, [sp, #320]
	ldp	q1, q0, [x8, #32]
	stp	q1, q0, [sp, #352]
Lloh10:
	adrp	x8, l___const.main.reply@PAGE
Lloh11:
	add	x8, x8, l___const.main.reply@PAGEOFF
	ldp	q0, q1, [x8]
	stp	q0, q1, [sp, #256]
	ldp	q0, q1, [x8, #32]
	stp	q0, q1, [sp, #288]
Ltmp26:
	mov	w0, #8                          ; =0x8
	bl	__Znwm
Ltmp27:
; %bb.50:
Ltmp29:
	mov	x21, x0
	bl	__ZNSt3__115__thread_structC1Ev
Ltmp30:
; %bb.51:
	str	x21, [sp, #208]
Ltmp32:
	mov	w0, #40                         ; =0x28
	bl	__Znwm
Ltmp33:
; %bb.52:
	mov	x3, x0
	str	xzr, [sp, #208]
	add	x8, sp, #608
	stp	x21, x8, [x0]
	add	x8, sp, #584
	add	x9, sp, #632
	stp	x8, x9, [x0, #16]
	add	x8, sp, #256
	str	x8, [x0, #32]
	stur	x0, [x29, #-104]
Ltmp35:
Lloh12:
	adrp	x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_1EEEEEPvS9_@PAGE
Lloh13:
	add	x2, x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_1EEEEEPvS9_@PAGEOFF
	add	x0, sp, #248
	mov	x1, #0                          ; =0x0
	bl	_pthread_create
Ltmp36:
; %bb.53:
	cbnz	w0, LBB0_82
; %bb.54:
Ltmp40:
	mov	w0, #8                          ; =0x8
	bl	__Znwm
Ltmp41:
; %bb.55:
Ltmp43:
	mov	x21, x0
	bl	__ZNSt3__115__thread_structC1Ev
Ltmp44:
; %bb.56:
	str	x21, [sp, #208]
Ltmp46:
	mov	w0, #40                         ; =0x28
	bl	__Znwm
Ltmp47:
; %bb.57:
	mov	x3, x0
	str	xzr, [sp, #208]
	add	x8, sp, #608
	stp	x21, x8, [x0]
	add	x8, sp, #560
	add	x9, sp, #632
	stp	x8, x9, [x0, #16]
	add	x8, sp, #320
	str	x8, [x0, #32]
	stur	x0, [x29, #-104]
Ltmp49:
Lloh14:
	adrp	x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_2EEEEEPvS9_@PAGE
Lloh15:
	add	x2, x2, __ZNSt3__114__thread_proxyB9nqe210106INS_5tupleIJNS_10unique_ptrINS_15__thread_structENS_14default_deleteIS3_EEEEZ4mainE3$_2EEEEEPvS9_@PAGEOFF
	add	x0, sp, #240
	mov	x1, #0                          ; =0x0
	bl	_pthread_create
Ltmp50:
; %bb.58:
	cbnz	w0, LBB0_83
; %bb.59:
	ldr	x8, [sp, #616]
	ldr	x9, [sp, #608]
	cmp	x8, x9
	b.eq	LBB0_63
; %bb.60:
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
LBB0_61:                                ; =>This Inner Loop Header: Depth=1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	str	w8, [x22]
	ldr	x8, [sp, #608]
	ldrsw	x8, [x8, x23]
	ldr	x8, [x25, x8, lsl #3]
	ldp	q0, q1, [x27]
	stp	q0, q1, [sp, #208]
Ltmp54:
	add	x0, sp, #208
	mov	x1, x21
	mov	x2, x22
	blr	x8
Ltmp55:
; %bb.62:                               ;   in Loop: Header=BB0_61 Depth=1
	; InlineAsm Start
	mrs	x8, TPIDR_EL0
	; InlineAsm End
	and	w8, w8, #0xfffff
	add	x19, x19, #1
	ldr	x9, [sp, #616]
	ldr	x10, [sp, #608]
	sub	x9, x9, x10
	asr	x9, x9, #2
	mul	x9, x9, x24
	str	w8, [x22, #4]
	add	x21, x21, #1280
	add	x22, x22, #24
	add	x23, x23, #20
	cmp	x19, x9
	b.lo	LBB0_61
LBB0_63:
Ltmp57:
	add	x0, sp, #248
	bl	__ZNSt3__16thread4joinEv
Ltmp58:
; %bb.64:
Ltmp59:
	add	x0, sp, #240
	bl	__ZNSt3__16thread4joinEv
Ltmp60:
; %bb.65:
	ldr	x8, [sp, #648]
	ldr	x8, [x8]
	ldr	x9, [sp, #616]
	ldr	x10, [sp, #608]
	sub	x9, x9, x10
	cmp	x8, x9, lsl #6
	b.ne	LBB0_80
; %bb.66:
	ldr	x9, [sp, #632]
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB0_80
; %bb.67:
	ldr	x9, [sp, #640]
	ldr	x9, [x9]
	cmp	x9, x8
	b.ne	LBB0_80
; %bb.68:
Lloh18:
	adrp	x0, l_.str.3@PAGE
Lloh19:
	add	x0, x0, l_.str.3@PAGEOFF
	bl	_puts
	ldr	x9, [sp, #616]
	ldr	x8, [sp, #608]
	cmp	x9, x8
	b.eq	LBB0_71
; %bb.69:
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
LBB0_70:                                ; =>This Inner Loop Header: Depth=1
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
	ldr	x15, [sp, #560]
	add	x15, x15, x22
	ldr	w16, [x15, #8]
	scvtf	d2, w16, #10
	ldr	x16, [sp, #584]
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
	ldr	x9, [sp, #616]
	ldr	x8, [sp, #608]
	sub	x9, x9, x8
	asr	x9, x9, #2
	mul	x9, x9, x28
	add	x22, x22, #24
	add	x19, x19, #20
	cmp	x23, x9
	b.lo	LBB0_70
LBB0_71:
	add	x0, sp, #240
	bl	__ZNSt3__16threadD1Ev
	add	x0, sp, #248
	bl	__ZNSt3__16threadD1Ev
	ldr	x0, [sp, #560]
	cbz	x0, LBB0_73
; %bb.72:
	str	x0, [sp, #568]
	bl	__ZdlPv
LBB0_73:
	ldr	x0, [sp, #584]
	cbz	x0, LBB0_75
; %bb.74:
	str	x0, [sp, #592]
	bl	__ZdlPv
LBB0_75:
	cbz	x20, LBB0_77
; %bb.76:
	mov	x0, x20
	bl	__ZdlPv
LBB0_77:
	ldr	x0, [sp, #608]
	cbz	x0, LBB0_79
; %bb.78:
	str	x0, [sp, #616]
	bl	__ZdlPv
LBB0_79:
	mov	w0, #0                          ; =0x0
	add	sp, sp, #3216
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #48]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #32]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp, #16]             ; 16-byte Folded Reload
	ldp	x28, x27, [sp], #96             ; 16-byte Folded Reload
	ret
LBB0_80:
Ltmp61:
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
	mov	w2, #141                        ; =0x8d
	bl	___assert_rtn
Ltmp62:
	b	LBB0_85
LBB0_81:
	bl	_main.cold.1
LBB0_82:
Ltmp37:
Lloh32:
	adrp	x1, l_.str.14@PAGE
Lloh33:
	add	x1, x1, l_.str.14@PAGEOFF
	bl	__ZNSt3__120__throw_system_errorEiPKc
Ltmp38:
	b	LBB0_85
LBB0_83:
Ltmp51:
Lloh34:
	adrp	x1, l_.str.14@PAGE
Lloh35:
	add	x1, x1, l_.str.14@PAGEOFF
	bl	__ZNSt3__120__throw_system_errorEiPKc
Ltmp52:
	b	LBB0_85
LBB0_84:
Ltmp23:
	bl	__ZNSt3__16vectorI3LogNS_9allocatorIS1_EEE20__throw_length_errorB9nqe210106Ev
Ltmp24:
LBB0_85:
	brk	#0x1
LBB0_86:
Ltmp22:
	b	LBB0_107
LBB0_87:
Ltmp19:
	b	LBB0_112
LBB0_88:
Ltmp25:
	ldr	x8, [sp, #608]
	cbz	x8, LBB0_110
	b	LBB0_115
LBB0_89:
Ltmp48:
	mov	x19, x0
	b	LBB0_96
LBB0_90:
Ltmp45:
	mov	x19, x0
	mov	x0, x21
	bl	__ZdlPv
	b	LBB0_103
LBB0_91:
Ltmp42:
	mov	x19, x0
	b	LBB0_103
LBB0_92:
Ltmp34:
	mov	x19, x0
	b	LBB0_98
LBB0_93:
Ltmp31:
	mov	x19, x0
	mov	x0, x21
	bl	__ZdlPv
	b	LBB0_104
LBB0_94:
Ltmp28:
	mov	x19, x0
	b	LBB0_104
LBB0_95:
Ltmp53:
	mov	x19, x0
	sub	x0, x29, #104
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev
LBB0_96:
	add	x0, sp, #208
	bl	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	b	LBB0_103
LBB0_97:
Ltmp39:
	mov	x19, x0
	sub	x0, x29, #104
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev
LBB0_98:
	add	x0, sp, #208
	bl	__ZNSt3__110unique_ptrINS_15__thread_structENS_14default_deleteIS1_EEED1B9nqe210106Ev
	b	LBB0_104
LBB0_99:
Ltmp56:
	b	LBB0_102
LBB0_100:
Ltmp14:
	ldr	x8, [sp, #608]
	cbz	x8, LBB0_110
	b	LBB0_115
LBB0_101:
Ltmp63:
LBB0_102:
	mov	x19, x0
	add	x0, sp, #240
	bl	__ZNSt3__16threadD1Ev
LBB0_103:
	add	x0, sp, #248
	bl	__ZNSt3__16threadD1Ev
LBB0_104:
	ldr	x0, [sp, #560]
	cbz	x0, LBB0_106
; %bb.105:
	str	x0, [sp, #568]
	bl	__ZdlPv
LBB0_106:
	mov	x0, x19
LBB0_107:
	ldr	x8, [sp, #584]
	cbnz	x8, LBB0_111
; %bb.108:
	cbnz	x20, LBB0_112
LBB0_109:
	ldr	x8, [sp, #608]
	cbnz	x8, LBB0_115
LBB0_110:
	bl	__Unwind_Resume
LBB0_111:
	str	x8, [sp, #592]
	mov	x19, x0
	mov	x0, x8
	bl	__ZdlPv
	mov	x0, x19
	cbz	x20, LBB0_109
LBB0_112:
	mov	x19, x0
	mov	x0, x20
	bl	__ZdlPv
	mov	x0, x19
	ldr	x8, [sp, #608]
	cbz	x8, LBB0_110
	b	LBB0_115
LBB0_113:
Ltmp6:
	ldr	x8, [sp, #608]
	cbz	x8, LBB0_110
	b	LBB0_115
LBB0_114:
Ltmp11:
	ldr	x8, [sp, #608]
	cbz	x8, LBB0_110
LBB0_115:
	str	x8, [sp, #616]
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
	.uleb128 Ltmp6-Lfunc_begin0             ;     jumps to Ltmp6
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp1-Lfunc_begin0             ; >> Call Site 2 <<
	.uleb128 Ltmp2-Ltmp1                    ;   Call between Ltmp1 and Ltmp2
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp2-Lfunc_begin0             ; >> Call Site 3 <<
	.uleb128 Ltmp3-Ltmp2                    ;   Call between Ltmp2 and Ltmp3
	.uleb128 Ltmp6-Lfunc_begin0             ;     jumps to Ltmp6
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp3-Lfunc_begin0             ; >> Call Site 4 <<
	.uleb128 Ltmp4-Ltmp3                    ;   Call between Ltmp3 and Ltmp4
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp4-Lfunc_begin0             ; >> Call Site 5 <<
	.uleb128 Ltmp5-Ltmp4                    ;   Call between Ltmp4 and Ltmp5
	.uleb128 Ltmp6-Lfunc_begin0             ;     jumps to Ltmp6
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp5-Lfunc_begin0             ; >> Call Site 6 <<
	.uleb128 Ltmp12-Ltmp5                   ;   Call between Ltmp5 and Ltmp12
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp12-Lfunc_begin0            ; >> Call Site 7 <<
	.uleb128 Ltmp13-Ltmp12                  ;   Call between Ltmp12 and Ltmp13
	.uleb128 Ltmp14-Lfunc_begin0            ;     jumps to Ltmp14
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp9-Lfunc_begin0             ; >> Call Site 8 <<
	.uleb128 Ltmp8-Ltmp9                    ;   Call between Ltmp9 and Ltmp8
	.uleb128 Ltmp11-Lfunc_begin0            ;     jumps to Ltmp11
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp15-Lfunc_begin0            ; >> Call Site 9 <<
	.uleb128 Ltmp16-Ltmp15                  ;   Call between Ltmp15 and Ltmp16
	.uleb128 Ltmp25-Lfunc_begin0            ;     jumps to Ltmp25
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp16-Lfunc_begin0            ; >> Call Site 10 <<
	.uleb128 Ltmp17-Ltmp16                  ;   Call between Ltmp16 and Ltmp17
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp17-Lfunc_begin0            ; >> Call Site 11 <<
	.uleb128 Ltmp18-Ltmp17                  ;   Call between Ltmp17 and Ltmp18
	.uleb128 Ltmp19-Lfunc_begin0            ;     jumps to Ltmp19
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp18-Lfunc_begin0            ; >> Call Site 12 <<
	.uleb128 Ltmp20-Ltmp18                  ;   Call between Ltmp18 and Ltmp20
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp20-Lfunc_begin0            ; >> Call Site 13 <<
	.uleb128 Ltmp21-Ltmp20                  ;   Call between Ltmp20 and Ltmp21
	.uleb128 Ltmp22-Lfunc_begin0            ;     jumps to Ltmp22
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp21-Lfunc_begin0            ; >> Call Site 14 <<
	.uleb128 Ltmp26-Ltmp21                  ;   Call between Ltmp21 and Ltmp26
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp26-Lfunc_begin0            ; >> Call Site 15 <<
	.uleb128 Ltmp27-Ltmp26                  ;   Call between Ltmp26 and Ltmp27
	.uleb128 Ltmp28-Lfunc_begin0            ;     jumps to Ltmp28
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp29-Lfunc_begin0            ; >> Call Site 16 <<
	.uleb128 Ltmp30-Ltmp29                  ;   Call between Ltmp29 and Ltmp30
	.uleb128 Ltmp31-Lfunc_begin0            ;     jumps to Ltmp31
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp32-Lfunc_begin0            ; >> Call Site 17 <<
	.uleb128 Ltmp33-Ltmp32                  ;   Call between Ltmp32 and Ltmp33
	.uleb128 Ltmp34-Lfunc_begin0            ;     jumps to Ltmp34
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp35-Lfunc_begin0            ; >> Call Site 18 <<
	.uleb128 Ltmp36-Ltmp35                  ;   Call between Ltmp35 and Ltmp36
	.uleb128 Ltmp39-Lfunc_begin0            ;     jumps to Ltmp39
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp40-Lfunc_begin0            ; >> Call Site 19 <<
	.uleb128 Ltmp41-Ltmp40                  ;   Call between Ltmp40 and Ltmp41
	.uleb128 Ltmp42-Lfunc_begin0            ;     jumps to Ltmp42
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp43-Lfunc_begin0            ; >> Call Site 20 <<
	.uleb128 Ltmp44-Ltmp43                  ;   Call between Ltmp43 and Ltmp44
	.uleb128 Ltmp45-Lfunc_begin0            ;     jumps to Ltmp45
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp46-Lfunc_begin0            ; >> Call Site 21 <<
	.uleb128 Ltmp47-Ltmp46                  ;   Call between Ltmp46 and Ltmp47
	.uleb128 Ltmp48-Lfunc_begin0            ;     jumps to Ltmp48
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp49-Lfunc_begin0            ; >> Call Site 22 <<
	.uleb128 Ltmp50-Ltmp49                  ;   Call between Ltmp49 and Ltmp50
	.uleb128 Ltmp53-Lfunc_begin0            ;     jumps to Ltmp53
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp54-Lfunc_begin0            ; >> Call Site 23 <<
	.uleb128 Ltmp55-Ltmp54                  ;   Call between Ltmp54 and Ltmp55
	.uleb128 Ltmp56-Lfunc_begin0            ;     jumps to Ltmp56
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp57-Lfunc_begin0            ; >> Call Site 24 <<
	.uleb128 Ltmp62-Ltmp57                  ;   Call between Ltmp57 and Ltmp62
	.uleb128 Ltmp63-Lfunc_begin0            ;     jumps to Ltmp63
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp62-Lfunc_begin0            ; >> Call Site 25 <<
	.uleb128 Ltmp37-Ltmp62                  ;   Call between Ltmp62 and Ltmp37
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp37-Lfunc_begin0            ; >> Call Site 26 <<
	.uleb128 Ltmp38-Ltmp37                  ;   Call between Ltmp37 and Ltmp38
	.uleb128 Ltmp39-Lfunc_begin0            ;     jumps to Ltmp39
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp51-Lfunc_begin0            ; >> Call Site 27 <<
	.uleb128 Ltmp52-Ltmp51                  ;   Call between Ltmp51 and Ltmp52
	.uleb128 Ltmp53-Lfunc_begin0            ;     jumps to Ltmp53
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp23-Lfunc_begin0            ; >> Call Site 28 <<
	.uleb128 Ltmp24-Ltmp23                  ;   Call between Ltmp23 and Ltmp24
	.uleb128 Ltmp25-Lfunc_begin0            ;     jumps to Ltmp25
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp24-Lfunc_begin0            ; >> Call Site 29 <<
	.uleb128 Lfunc_end0-Ltmp24              ;   Call between Ltmp24 and Lfunc_end0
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
	mov	w2, #101                        ; =0x65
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
	mov	w2, #102                        ; =0x66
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
	mov	w23, #0                         ; =0x0
	mov	w25, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x26, #1                         ; =0x1
	movk	x26, #8192, lsl #48
	mov	x8, x1
	b	LBB40_2
LBB40_1:                                ;   in Loop: Header=BB40_2 Depth=1
	add	x22, x8, x22
	add	w23, w23, #1
	cmp	w23, #1280
	b.eq	LBB40_6
LBB40_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB40_5 Depth 2
	mov	x24, x8
	cmp	w23, #256
	b.ne	LBB40_4
; %bb.3:                                ;   in Loop: Header=BB40_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w25, #0                         ; =0x0
LBB40_4:                                ;   in Loop: Header=BB40_2 Depth=1
	add	x8, x24, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #16]
	mov	x10, x24
	; InlineAsm Start
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	; InlineAsm End
	; InlineAsm Start
	eor	x9, x9, x10
	eor	x9, x9, x10
	; InlineAsm End
	ldapr	x10, [x9]
	cmp	x10, x8
	cinc	w25, w25, eq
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
	str	w25, [x20, #8]
	mov	w8, #2560                       ; =0xa00
	mov	w9, #1280                       ; =0x500
	movk	w9, #25, lsl #16
	madd	x8, x19, x8, x9
	cmp	x22, x8, lsr #1
	b.ne	LBB40_9
; %bb.7:
	add	x8, x19, #1279
	cmp	x24, x8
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
	mov	w2, #101                        ; =0x65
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
	mov	w2, #102                        ; =0x66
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
	mov	w2, #102                        ; =0x66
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
	mov	w22, #0                         ; =0x0
	mov	w23, #0                         ; =0x0
	mov	x0, #0                          ; =0x0
	mov	x24, #1                         ; =0x1
	movk	x24, #8192, lsl #48
	mov	x8, x1
	b	LBB42_2
LBB42_1:                                ;   in Loop: Header=BB42_2 Depth=1
	add	w23, w23, #1
	cmp	w23, #1280
	b.eq	LBB42_6
LBB42_2:                                ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB42_5 Depth 2
	mov	x25, x8
	cmp	w23, #256
	b.ne	LBB42_4
; %bb.3:                                ;   in Loop: Header=BB42_2 Depth=1
	bl	__ZNSt3__16chrono12steady_clock3nowEv
	mov	w22, #0                         ; =0x0
LBB42_4:                                ;   in Loop: Header=BB42_2 Depth=1
	add	x8, x25, #1
	ldr	x9, [x21]
	stlr	x8, [x9]
	ldr	x9, [x21, #8]
	stlr	x8, [x9]
	ldr	x9, [x21, #24]
	mov	x10, x25
	; InlineAsm Start
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	mul	x10, x10, x24
	; InlineAsm End
	; InlineAsm Start
	eor	x9, x9, x10
	eor	x9, x9, x10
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
	cmp	x25, x8
	b.ne	LBB42_8
; %bb.7:
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	ldp	x26, x25, [sp], #80             ; 16-byte Folded Reload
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
	mov	w2, #102                        ; =0x66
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
	mov	w2, #101                        ; =0x65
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
	mov	w2, #102                        ; =0x66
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
	mov	x26, #1                         ; =0x1
	movk	x26, #8192, lsl #48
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
	ldr	x9, [x21, #24]
	mov	x10, x23
	; InlineAsm Start
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	mul	x10, x10, x26
	; InlineAsm End
	; InlineAsm Start
	eor	x9, x9, x10
	eor	x9, x9, x10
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
	mov	w2, #101                        ; =0x65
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
	mov	w2, #102                        ; =0x66
	bl	___assert_rtn
	.loh AdrpAdd	Lloh124, Lloh125
	.loh AdrpAdd	Lloh122, Lloh123
	.loh AdrpAdd	Lloh120, Lloh121
	.loh AdrpAdd	Lloh130, Lloh131
	.loh AdrpAdd	Lloh128, Lloh129
	.loh AdrpAdd	Lloh126, Lloh127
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
Lloh132:
	adrp	x0, l_.str.5@PAGE
Lloh133:
	add	x0, x0, l_.str.5@PAGEOFF
	bl	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.loh AdrpAdd	Lloh132, Lloh133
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
Ltmp64:
	mov	x1, x20
	bl	__ZNSt12length_errorC1B9nqe210106EPKc
Ltmp65:
; %bb.1:
Lloh134:
	adrp	x1, __ZTISt12length_error@GOTPAGE
Lloh135:
	ldr	x1, [x1, __ZTISt12length_error@GOTPAGEOFF]
Lloh136:
	adrp	x2, __ZNSt12length_errorD1Ev@GOTPAGE
Lloh137:
	ldr	x2, [x2, __ZNSt12length_errorD1Ev@GOTPAGEOFF]
	mov	x0, x19
	bl	___cxa_throw
LBB46_2:
Ltmp66:
	mov	x20, x0
	mov	x0, x19
	bl	___cxa_free_exception
	mov	x0, x20
	bl	__Unwind_Resume
	.loh AdrpLdrGot	Lloh136, Lloh137
	.loh AdrpLdrGot	Lloh134, Lloh135
Lfunc_end1:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table46:
Lexception1:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end1-Lcst_begin1
Lcst_begin1:
	.uleb128 Lfunc_begin1-Lfunc_begin1      ; >> Call Site 1 <<
	.uleb128 Ltmp64-Lfunc_begin1            ;   Call between Lfunc_begin1 and Ltmp64
	.byte	0                               ;     has no landing pad
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp64-Lfunc_begin1            ; >> Call Site 2 <<
	.uleb128 Ltmp65-Ltmp64                  ;   Call between Ltmp64 and Ltmp65
	.uleb128 Ltmp66-Lfunc_begin1            ;     jumps to Ltmp66
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp65-Lfunc_begin1            ; >> Call Site 3 <<
	.uleb128 Lfunc_end1-Ltmp65              ;   Call between Ltmp65 and Lfunc_end1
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
Lloh138:
	adrp	x8, __ZTVSt12length_error@GOTPAGE
Lloh139:
	ldr	x8, [x8, __ZTVSt12length_error@GOTPAGEOFF]
	add	x8, x8, #16
	str	x8, [x0]
	ldp	x29, x30, [sp], #16             ; 16-byte Folded Reload
	ret
	.loh AdrpLdrGot	Lloh138, Lloh139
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
Lloh140:
	adrp	x1, __ZTISt20bad_array_new_length@GOTPAGE
Lloh141:
	ldr	x1, [x1, __ZTISt20bad_array_new_length@GOTPAGEOFF]
Lloh142:
	adrp	x2, __ZNSt20bad_array_new_lengthD1Ev@GOTPAGE
Lloh143:
	ldr	x2, [x2, __ZNSt20bad_array_new_lengthD1Ev@GOTPAGEOFF]
	bl	___cxa_throw
	.loh AdrpLdrGot	Lloh142, Lloh143
	.loh AdrpLdrGot	Lloh140, Lloh141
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
Lloh144:
	adrp	x0, l_.str.5@PAGE
Lloh145:
	add	x0, x0, l_.str.5@PAGEOFF
	bl	__ZNSt3__120__throw_length_errorB9nqe210106EPKc
	.loh AdrpAdd	Lloh144, Lloh145
	.cfi_endproc
                                        ; -- End function
	.section	__TEXT,__literal16,16byte_literals
	.p2align	4, 0x0                          ; -- Begin function _ZNSt3__124uniform_int_distributionIlEclINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEEElRT_RKNS1_10param_typeE
lCPI50_0:
	.quad	64                              ; 0x40
	.quad	32                              ; 0x20
lCPI50_1:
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
	b.eq	LBB50_14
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
	cbz	x19, LBB50_7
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
	b.ls	LBB50_5
; %bb.3:
	add	x9, x9, #1
	and	w8, w10, #0xff
	and	w11, w9, #0xff
	udiv	w8, w8, w11
	stp	x8, x9, [sp, #16]
	cmp	w8, #63
	b.hi	LBB50_8
; %bb.4:
	mov	x11, #-1                        ; =0xffffffffffffffff
	lsl	x11, x11, x8
	and	x11, x11, #0x100000000
	str	x11, [sp, #40]
LBB50_5:
	and	w11, w9, #0xff
	and	w10, w10, #0xff
	udiv	w12, w10, w11
	msub	w10, w12, w11, w10
	sub	x9, x9, x10
	str	x9, [sp, #32]
	mov	x20, x2
	cmp	x8, #63
	b.hs	LBB50_9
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
	b	LBB50_10
LBB50_7:
	str	x1, [sp]
Lloh146:
	adrp	x8, lCPI50_0@PAGE
Lloh147:
	ldr	q0, [x8, lCPI50_0@PAGEOFF]
	stur	q0, [sp, #8]
	mov	w8, #2                          ; =0x2
	dup.2d	v0, x8
	stur	q0, [sp, #24]
Lloh148:
	adrp	x8, lCPI50_1@PAGE
Lloh149:
	ldr	q0, [x8, lCPI50_1@PAGEOFF]
	stur	q0, [sp, #40]
	movi.2d	v0, #0xffffffffffffffff
	str	d0, [sp, #56]
	mov	x0, sp
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	b	LBB50_13
LBB50_8:
	mov	x20, x2
	msub	w8, w8, w9, w10
	sub	x8, x9, w8, uxtb
	stp	x8, xzr, [sp, #32]
	mov	w8, #64                         ; =0x40
LBB50_9:
	str	xzr, [sp, #48]
	neg	w9, w8
	mov	w8, #-1                         ; =0xffffffff
	lsr	w9, w8, w9
	str	w9, [sp, #56]
LBB50_10:
	str	w8, [sp, #60]
LBB50_11:                               ; =>This Inner Loop Header: Depth=1
	mov	x0, sp
	bl	__ZNSt3__125__independent_bits_engineINS_23mersenne_twister_engineIjLm32ELm624ELm397ELm31ELj2567483615ELm11ELj4294967295ELm7ELj2636928640ELm15ELj4022730752ELm18ELj1812433253EEEmE6__evalENS_17integral_constantIbLb1EEE
	cmp	x0, x19
	b.hs	LBB50_11
; %bb.12:
	ldr	x8, [x20]
	add	x0, x8, x0
LBB50_13:
	ldp	x29, x30, [sp, #80]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #64]             ; 16-byte Folded Reload
	add	sp, sp, #96
LBB50_14:
	ret
	.loh AdrpLdr	Lloh148, Lloh149
	.loh AdrpLdr	Lloh146, Lloh147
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
	cbz	x12, LBB51_5
; %bb.1:
	ldr	x13, [x0]
	ldr	x14, [x0, #40]
	ldr	x16, [x0, #16]
	ldr	x15, [x13, #2496]
	cmp	x16, #64
	b.hs	LBB51_7
; %bb.2:
	mov	x8, #0                          ; =0x0
	mov	x17, #0                         ; =0x0
	mov	x1, #3361                       ; =0xd21
	movk	x1, #8402, lsl #16
	movk	x1, #53773, lsl #32
	movk	x1, #3360, lsl #48
	mov	w2, #624                        ; =0x270
LBB51_3:                                ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB51_3
; %bb.4:                                ;   in Loop: Header=BB51_3 Depth=1
	lsl	x8, x8, x16
	ldr	w4, [x0, #56]
	and	w3, w4, w3
	add	x8, x8, x3
	add	x17, x17, #1
	cmp	x17, x12
	b.ne	LBB51_3
	b	LBB51_11
LBB51_5:
	mov	x8, #0                          ; =0x0
	ldr	x14, [x0, #24]
	cmp	x12, x14
	b.lo	LBB51_12
LBB51_6:
	mov	x0, x8
	ret
LBB51_7:
	mov	x8, #0                          ; =0x0
	mov	x16, #3361                      ; =0xd21
	movk	x16, #8402, lsl #16
	movk	x16, #53773, lsl #32
	movk	x16, #3360, lsl #48
	mov	w17, #624                       ; =0x270
LBB51_8:                                ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB51_8
; %bb.9:                                ;   in Loop: Header=BB51_8 Depth=1
	add	x8, x8, #1
	cmp	x8, x12
	b.ne	LBB51_8
; %bb.10:
	ldr	w8, [x0, #56]
	and	w8, w8, w1
LBB51_11:
	str	x15, [x13, #2496]
	ldr	x14, [x0, #24]
	cmp	x12, x14
	b.hs	LBB51_6
LBB51_12:
	ldr	x13, [x0]
	ldr	x15, [x0, #48]
	ldr	x17, [x0, #16]
	ldr	x16, [x13, #2496]
	cmp	x17, #63
	b.hs	LBB51_17
; %bb.13:
	add	x17, x17, #1
	mov	x1, #3361                       ; =0xd21
	movk	x1, #8402, lsl #16
	movk	x1, #53773, lsl #32
	movk	x1, #3360, lsl #48
	mov	w2, #624                        ; =0x270
LBB51_14:                               ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB51_14
; %bb.15:                               ;   in Loop: Header=BB51_14 Depth=1
	lsl	x8, x8, x17
	ldr	w4, [x0, #60]
	and	w3, w4, w3
	add	x8, x8, x3
	add	x12, x12, #1
	cmp	x12, x14
	b.ne	LBB51_14
; %bb.16:
	str	x16, [x13, #2496]
	mov	x0, x8
	ret
LBB51_17:
	mov	x8, #3361                       ; =0xd21
	movk	x8, #8402, lsl #16
	movk	x8, #53773, lsl #32
	movk	x8, #3360, lsl #48
	mov	w17, #624                       ; =0x270
LBB51_18:                               ; =>This Inner Loop Header: Depth=1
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
	b.ls	LBB51_18
; %bb.19:                               ;   in Loop: Header=BB51_18 Depth=1
	add	x12, x12, #1
	cmp	x12, x14
	b.ne	LBB51_18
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
Ltmp67:
	bl	__ZNSt3__119__thread_local_dataEv
Ltmp68:
; %bb.1:
	ldr	x1, [x19]
	str	xzr, [x19]
	ldr	x0, [x0]
Ltmp69:
	bl	_pthread_setspecific
Ltmp70:
; %bb.2:
	ldr	x8, [x19, #8]
	ldp	x8, x9, [x8]
	cmp	x9, x8
	b.eq	LBB52_6
; %bb.3:
	mov	x21, #0                         ; =0x0
	mov	x20, #0                         ; =0x0
	mov	x22, #0                         ; =0x0
	mov	x23, #0                         ; =0x0
	mov	x24, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x24, #52429
LBB52_4:                                ; =>This Inner Loop Header: Depth=1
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
Ltmp72:
	add	x0, sp, #16
	mov	x1, x20
	blr	x8
Ltmp73:
; %bb.5:                                ;   in Loop: Header=BB52_4 Depth=1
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
	b.lo	LBB52_4
LBB52_6:
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB52_8
; %bb.7:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB52_8:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, #0                          ; =0x0
	ldp	x29, x30, [sp, #96]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #80]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #64]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #48]             ; 16-byte Folded Reload
	add	sp, sp, #112
	ret
LBB52_9:
Ltmp71:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
LBB52_10:
Ltmp74:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_1EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
Lfunc_end2:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table52:
Lexception2:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end2-Lcst_begin2
Lcst_begin2:
	.uleb128 Ltmp67-Lfunc_begin2            ; >> Call Site 1 <<
	.uleb128 Ltmp70-Ltmp67                  ;   Call between Ltmp67 and Ltmp70
	.uleb128 Ltmp71-Lfunc_begin2            ;     jumps to Ltmp71
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp72-Lfunc_begin2            ; >> Call Site 2 <<
	.uleb128 Ltmp73-Ltmp72                  ;   Call between Ltmp72 and Ltmp73
	.uleb128 Ltmp74-Lfunc_begin2            ;     jumps to Ltmp74
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp73-Lfunc_begin2            ; >> Call Site 3 <<
	.uleb128 Lfunc_end2-Ltmp73              ;   Call between Ltmp73 and Lfunc_end2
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
	cbz	x19, LBB53_4
; %bb.1:
	mov	x20, x0
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB53_3
; %bb.2:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB53_3:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, x20
LBB53_4:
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
	cbz	x0, LBB54_2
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
LBB54_2:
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
Ltmp75:
	bl	__ZNSt3__119__thread_local_dataEv
Ltmp76:
; %bb.1:
	ldr	x1, [x19]
	str	xzr, [x19]
	ldr	x0, [x0]
Ltmp77:
	bl	_pthread_setspecific
Ltmp78:
; %bb.2:
	ldr	x8, [x19, #8]
	ldp	x8, x9, [x8]
	cmp	x9, x8
	b.eq	LBB55_6
; %bb.3:
	mov	x21, #0                         ; =0x0
	mov	x20, #0                         ; =0x0
	mov	x22, #0                         ; =0x0
	mov	x3, #0                          ; =0x0
	mov	x23, #0                         ; =0x0
	mov	x24, #-3689348814741910324      ; =0xcccccccccccccccc
	movk	x24, #52429
LBB55_4:                                ; =>This Inner Loop Header: Depth=1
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
Ltmp80:
	add	x4, x11, x22
	mov	x2, x20
	blr	x9
Ltmp81:
; %bb.5:                                ;   in Loop: Header=BB55_4 Depth=1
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
	b.lo	LBB55_4
LBB55_6:
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB55_8
; %bb.7:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB55_8:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, #0                          ; =0x0
	ldp	x29, x30, [sp, #64]             ; 16-byte Folded Reload
	ldp	x20, x19, [sp, #48]             ; 16-byte Folded Reload
	ldp	x22, x21, [sp, #32]             ; 16-byte Folded Reload
	ldp	x24, x23, [sp, #16]             ; 16-byte Folded Reload
	add	sp, sp, #80
	ret
LBB55_9:
Ltmp79:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
LBB55_10:
Ltmp82:
	mov	x19, x0
	add	x0, sp, #8
	bl	__ZNSt3__110unique_ptrINS_5tupleIJNS0_INS_15__thread_structENS_14default_deleteIS2_EEEEZ4mainE3$_2EEENS3_IS7_EEED1B9nqe210106Ev
	mov	x0, x19
	bl	__Unwind_Resume
Lfunc_end3:
	.cfi_endproc
	.section	__TEXT,__gcc_except_tab
	.p2align	2, 0x0
GCC_except_table55:
Lexception3:
	.byte	255                             ; @LPStart Encoding = omit
	.byte	255                             ; @TType Encoding = omit
	.byte	1                               ; Call site Encoding = uleb128
	.uleb128 Lcst_end3-Lcst_begin3
Lcst_begin3:
	.uleb128 Ltmp75-Lfunc_begin3            ; >> Call Site 1 <<
	.uleb128 Ltmp78-Ltmp75                  ;   Call between Ltmp75 and Ltmp78
	.uleb128 Ltmp79-Lfunc_begin3            ;     jumps to Ltmp79
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp80-Lfunc_begin3            ; >> Call Site 2 <<
	.uleb128 Ltmp81-Ltmp80                  ;   Call between Ltmp80 and Ltmp81
	.uleb128 Ltmp82-Lfunc_begin3            ;     jumps to Ltmp82
	.byte	0                               ;   On action: cleanup
	.uleb128 Ltmp81-Lfunc_begin3            ; >> Call Site 3 <<
	.uleb128 Lfunc_end3-Ltmp81              ;   Call between Ltmp81 and Lfunc_end3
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
	cbz	x19, LBB56_4
; %bb.1:
	mov	x20, x0
	ldr	x0, [x19]
	str	xzr, [x19]
	cbz	x0, LBB56_3
; %bb.2:
	bl	__ZNSt3__115__thread_structD1Ev
	bl	__ZdlPv
LBB56_3:
	mov	x0, x19
	bl	__ZdlPv
	mov	x0, x20
LBB56_4:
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
Lloh150:
	adrp	x0, l___func__.main@PAGE
Lloh151:
	add	x0, x0, l___func__.main@PAGEOFF
Lloh152:
	adrp	x1, l_.str@PAGE
Lloh153:
	add	x1, x1, l_.str@PAGEOFF
Lloh154:
	adrp	x3, l_.str.1@PAGE
Lloh155:
	add	x3, x3, l_.str.1@PAGEOFF
	mov	w2, #108                        ; =0x6c
	bl	___assert_rtn
	.loh AdrpAdd	Lloh154, Lloh155
	.loh AdrpAdd	Lloh152, Lloh153
	.loh AdrpAdd	Lloh150, Lloh151
	.cfi_endproc
                                        ; -- End function
	.section	__TEXT,__cstring,cstring_literals
l___func__.main:                        ; @__func__.main
	.asciz	"main"

l_.str:                                 ; @.str
	.asciz	"pulse.cc"

l_.str.1:                               ; @.str.1
	.asciz	"argc==3"

	.section	__TEXT,__const
	.p2align	2, 0x0                          ; @_ZL7clients
__ZL7clients:
	.long	0                               ; 0x0
	.long	1                               ; 0x1
	.long	2                               ; 0x2
	.long	3                               ; 0x3
	.long	4                               ; 0x4
	.long	5                               ; 0x5

	.p2align	2, 0x0                          ; @_ZL7servers
__ZL7servers:
	.long	0                               ; 0x0
	.long	1                               ; 0x1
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
