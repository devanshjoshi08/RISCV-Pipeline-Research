// Alternative high half is unrestricted. Check the simulator's local call and the raw mask.
module direct(input [63:0] x, input [31:0] upper, output bad);
    `include "sim.svh"
    `include "threshold.svh"
    `include "oracle.svh"
    wire [6:0] n=suffix(x);
    wire [31:0] view=tc_threshold(x);
    wire [31:0] expected=x[31:0]^((n>=32) ? 32'h60000000 : 32'h0);
    wire [31:0] simulator=tc_project32({~x[3],x[62:0]});
    assign bad=view!=expected || simulator!=expected
        || view!=tc_threshold({upper,x[31:0]})
        || ((view==oracle_literal(x)) != (n<32 || n>=63))
        || suffix({upper,view})>=32
        || tc_threshold({upper,view})!=view
        || tc_threshold(64'h0)!=tc_threshold(64'h60000000);
endmodule
