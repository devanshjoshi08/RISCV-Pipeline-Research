module direct(input [63:0] x,output bad);
    `include "project.svh"
    `include "views.svh"
    `include "oracle.svh"
    `include "spread.svh"
    `include "replace.svh"
    wire [31:0] a=tc_spread(x);
    assign bad=a!=spread_oracle(x) || a[26]!=x[26] || a[23:0]!=x[23:0]
        || a!=tc_spread(x^64'h8000000000000000)
        || ((a^oracle_literal(x))!=(a[31]^x[31] ? 32'h84000000 : 32'h0));
endmodule
