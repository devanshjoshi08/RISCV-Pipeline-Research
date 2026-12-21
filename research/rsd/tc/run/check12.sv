module miter12(input [29:0] h, input y0,y1,en0,en1, output bad);
    `include "phase.svh"
    `include "union.svh"
    wire [29:0] mid=en0?phase_next(h,y0,30,22,12,1):h;
    wire [29:0] expect12=en1&&!(en0&&y0)?phase_next(mid,y1,30,22,12,1):mid;
    wire [29:0] split;
    direct30 #(6) dut(h,y0,y1,en0,en1,split);
    assign bad = (expect12!=split) || (tc_next(h,y0,4096)!=phase_next(h,y0,30,22,12,1));
endmodule
