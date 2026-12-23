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
	b.lt	LBB4_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB4_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	str	x9, [x0]
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #15
	cmp	w3, w10, uxth
	cset	w10, ls
	add	x9, x9, x2
	str	x9, [x0, w10, uxtw #3]
	ldr	x1, [x0]
	subs	w4, w4, #1
	b.ne	LBB4_2
LBB4_3:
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
	b.lt	LBB5_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB5_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	str	x9, [x0]
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #15
	and	w10, w10, #0xffff
	cmp	w10, w3
	cset	w10, hs
	add	x9, x9, x2
	str	x9, [x0, w10, uxtw #3]
	csinc	x1, x9, x1, lo
	subs	w4, w4, #1
	b.ne	LBB5_2
LBB5_3:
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
	b.lt	LBB6_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB6_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	str	x9, [x0]
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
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
	b.ne	LBB6_2
LBB6_3:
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
	b.lt	LBB7_3
; %bb.1:
	mov	w8, #13613                      ; =0x352d
	movk	w8, #32747, lsl #16
LBB7_2:                                 ; =>This Inner Loop Header: Depth=1
	add	x9, x1, #1
	eor	w10, w9, w9, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #16
	mul	w10, w10, w8
	eor	w10, w10, w10, lsr #15
	cmp	w3, w10, uxth
	cset	w10, ls
	str	x9, [x0]
	add	x9, x9, x2
	str	x9, [x0, w10, uxtw #3]
	ldr	x1, [x0]
	subs	w4, w4, #1
	b.ne	LBB7_2
LBB7_3:
	mov	x0, x1
	ret
	.cfi_endproc
                                        ; -- End function
.subsections_via_symbols
