module proof(input logic [63:0] h, input logic a, input logic b, output logic bad);
    `include "append.svh"
    `include "dual.svh"
    wire [63:0] first_step = tc_step64(h, a, 1'b1);
    wire [63:0] serial = tc_step64(first_step, b, 1'b1);
    wire [63:0] dual = tc_dual(h, a, b);
    assign bad = serial != dual;
endmodule
