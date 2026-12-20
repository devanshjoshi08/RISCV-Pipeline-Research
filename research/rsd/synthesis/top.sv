// SHAPE 0 unconditional, 1 enabled, 2 independently enabled pair,
// 3 enabled pair with RSD's taken-lane-zero short circuit.
module top #(parameter [3:0] MODE = 0, parameter integer SHAPE=0) (
    input wire [9:0] h,
    input wire y0, y1, en0, en1,
    output wire [9:0] q
);
    `include "advance.svh"
    wire [9:0] step0 = next10(h, y0, MODE);
    wire [9:0] mid = en0 ? step0 : h;
    wire do1 = en1 && !(SHAPE == 3 && en0 && y0);
    wire [9:0] step1 = next10(mid, y1, MODE);
    assign q = SHAPE == 0 ? step0 :
               SHAPE == 1 ? mid :
               do1 ? step1 : mid;
endmodule
