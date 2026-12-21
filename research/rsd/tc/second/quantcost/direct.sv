module direct(input [63:0] x, output bad);
    `include "project.svh"
    `include "views.svh"
    `include "oracle.svh"
    wire [31:0] a=tc_literal(x), b=tc_quantized(x);
    assign bad = a != oracle_literal(x) || b != oracle_quantized(x)
        || a[31]!=x[31] || a[23:0]!=x[23:0] || b[23:0]!=x[23:0]
        || tc_literal(x ^ 64'h8000000000000000)!=a
        || tc_quantized(x ^ 64'he000000000000000)!=b
        || tc_literal(0)!=32'h60000000 || tc_literal(64'h60000000)!=tc_literal(0)
        || tc_quantized(0)!=32'hff000000 || tc_quantized(64'hff000000)!=tc_quantized(0);
endmodule
