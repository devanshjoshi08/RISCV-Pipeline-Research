	.build_version macos, 26, 0	sdk_version 26, 5
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_loop10                         ; -- Begin function loop10
	.p2align	2
_loop10:                                ; @loop10
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB0_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB0_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	str	x9, [x0]
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #15
	cmp	w3, w10, uxth
	cset	w10, ls
	add	x9, x9, x2
	str	x9, [x0, w10, uxtw #3]
	ldr	x1, [x0]
	subs	w4, w4, #1
	b.ne	LBB0_2
LBB0_3:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_loop11                         ; -- Begin function loop11
	.p2align	2
_loop11:                                ; @loop11
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB1_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB1_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	str	x9, [x0]
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #15
	and	w10, w10, #0xffff
	cmp	w10, w3
	cset	w10, hs
	add	x9, x9, x2
	str	x9, [x0, w10, uxtw #3]
	csinc	x1, x9, x1, lo
	subs	w4, w4, #1
	b.ne	LBB1_2
LBB1_3:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_loop12                         ; -- Begin function loop12
	.p2align	2
_loop12:                                ; @loop12
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB2_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB2_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	str	x9, [x0]
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #15
	and	w10, w10, #0xffff
	cmp	w10, w3
	cset	w10, hs
	add	x11, x9, x2
	str	x11, [x0, w10, uxtw #3]
	csel	x10, xzr, x2, hs
	add	x1, x10, x9
	subs	w4, w4, #1
	b.ne	LBB2_2
LBB2_3:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_loop13                         ; -- Begin function loop13
	.p2align	2
_loop13:                                ; @loop13
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB3_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB3_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #15
	cmp	w3, w10, uxth
	cset	w10, ls
	str	x9, [x0]
	add	x9, x9, x2
	str	x9, [x0, w10, uxtw #3]
	ldr	x1, [x0]
	subs	w4, w4, #1
	b.ne	LBB3_2
LBB3_3:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_loop50                         ; -- Begin function loop50
	.p2align	2
_loop50:                                ; @loop50
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB4_5
; %bb.1:
	mov	w8, #0                          ; =0x0
	mov	w9, #13613                      ; =0x352d
	movk	w9, #32747, lsl #16
LBB4_2:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB4_3 Depth 2
	add	x10, x1, #1
	str	x10, [x0]
	mov	w11, #5                         ; =0x5
	mov	x12, x10
LBB4_3:                                 ;   Parent Loop BB4_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	eor	w12, w12, w12, lsr #16
	mul	w12, w12, w9
	subs	w11, w11, #1
	b.ne	LBB4_3
; %bb.4:                                ;   in Loop: Header=BB4_2 Depth=1
	eor	w11, w12, w12, lsr #15
	cmp	w3, w11, uxth
	cset	w11, ls
	add	x10, x10, x2
	str	x10, [x0, w11, uxtw #3]
	ldr	x1, [x0]
	add	w8, w8, #1
	cmp	w8, w4
	b.ne	LBB4_2
LBB4_5:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_loop51                         ; -- Begin function loop51
	.p2align	2
_loop51:                                ; @loop51
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB5_5
; %bb.1:
	mov	w8, #0                          ; =0x0
	mov	w9, #13613                      ; =0x352d
	movk	w9, #32747, lsl #16
LBB5_2:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB5_3 Depth 2
	add	x10, x1, #1
	str	x10, [x0]
	mov	w11, #5                         ; =0x5
	mov	x12, x10
LBB5_3:                                 ;   Parent Loop BB5_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	eor	w12, w12, w12, lsr #16
	mul	w12, w12, w9
	subs	w11, w11, #1
	b.ne	LBB5_3
; %bb.4:                                ;   in Loop: Header=BB5_2 Depth=1
	eor	w11, w12, w12, lsr #15
	and	w11, w11, #0xffff
	cmp	w11, w3
	cset	w11, hs
	add	x12, x10, x2
	str	x12, [x0, w11, uxtw #3]
	csel	x1, x10, x12, hs
	add	w8, w8, #1
	cmp	w8, w4
	b.ne	LBB5_2
LBB5_5:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_loop52                         ; -- Begin function loop52
	.p2align	2
_loop52:                                ; @loop52
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB6_5
; %bb.1:
	mov	w8, #0                          ; =0x0
	mov	w9, #13613                      ; =0x352d
	movk	w9, #32747, lsl #16
LBB6_2:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB6_3 Depth 2
	add	x10, x1, #1
	str	x10, [x0]
	mov	w11, #5                         ; =0x5
	mov	x12, x10
LBB6_3:                                 ;   Parent Loop BB6_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	eor	w12, w12, w12, lsr #16
	mul	w12, w12, w9
	subs	w11, w11, #1
	b.ne	LBB6_3
; %bb.4:                                ;   in Loop: Header=BB6_2 Depth=1
	eor	w11, w12, w12, lsr #15
	and	w11, w11, #0xffff
	cmp	w11, w3
	cset	w11, hs
	add	x12, x10, x2
	str	x12, [x0, w11, uxtw #3]
	csel	x11, xzr, x2, hs
	add	x1, x11, x10
	add	w8, w8, #1
	cmp	w8, w4
	b.ne	LBB6_2
LBB6_5:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
	.globl	_loop53                         ; -- Begin function loop53
	.p2align	2
_loop53:                                ; @loop53
	.cfi_startproc
; %bb.0:
	cmp	w4, #1
	b.lt	LBB7_5
; %bb.1:
	mov	w8, #0                          ; =0x0
	mov	w9, #13613                      ; =0x352d
	movk	w9, #32747, lsl #16
LBB7_2:                                 ; =>This Loop Header: Depth=1
                                        ;     Child Loop BB7_3 Depth 2
	add	x10, x1, #1
	mov	w11, #5                         ; =0x5
	mov	x12, x10
LBB7_3:                                 ;   Parent Loop BB7_2 Depth=1
                                        ; =>  This Inner Loop Header: Depth=2
	eor	w12, w12, w12, lsr #16
	mul	w12, w12, w9
	subs	w11, w11, #1
	b.ne	LBB7_3
; %bb.4:                                ;   in Loop: Header=BB7_2 Depth=1
	eor	w11, w12, w12, lsr #15
	cmp	w3, w11, uxth
	cset	w11, ls
	str	x10, [x0]
	add	x10, x10, x2
	str	x10, [x0, w11, uxtw #3]
	ldr	x1, [x0]
	add	w8, w8, #1
	cmp	w8, w4
	b.ne	LBB7_2
LBB7_5:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
.subsections_via_symbols
