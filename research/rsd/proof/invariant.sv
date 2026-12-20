// The input is an arbitrary history of true outcomes, newest at bit zero.
// With zero left-padding, 157 bits are sufficient for saturation at 30+127.
module invariant(input wire [156:0] past, input wire y, output wire bad);
    `include "phase.svh"

    // This encoder reads the uncompressed stream directly. It never uses the
    // current compressed state to compute the next phase.
    function automatic [29:0] encode(input logic [156:0] truth);
        logic [29:0] pattern;
        logic [6:0] beyond;
        logic continuing;
        integer i;
        begin
            pattern = {15{truth[1:0]}};
            beyond = 0;
            continuing = 1;
            for (i=30; i<=156; i=i+1) begin
                continuing = continuing && (truth[i]==truth[i-2]);
                if (continuing) beyond = i - 29;
            end
            if (truth[21:0]!=pattern[21:0]) encode = truth[29:0];
            else if (truth[29:0]!=pattern) encode = {~pattern[29],truth[28:0]};
            else encode = pattern ^ {1'b0,~beyond,22'b0};
        end
    endfunction

    function automatic [28:0] recent(input logic [29:0] h);
        logic [29:0] pattern;
        begin
            pattern = {15{h[1:0]}};
            if ((h[21:0]==pattern[21:0]) && (h[29]==pattern[29]))
                recent=pattern[28:0];
            else recent=h[28:0];
        end
    endfunction

    wire [156:0] future = {past[155:0],y};
    wire [29:0] h = encode(past);
    wire [29:0] impl = phase_next(h,y,30,22,2,1);
    `ifdef MUTATE
        // Negative control. Flip the low count bit at first entry into a
        // fully periodic suffix, leaving decoded recent outcomes untouched.
        wire entry = (future[29:0]=={15{future[1:0]}}) &&
                     (past[29:0]!={15{past[1:0]}});
        wire [29:0] actual = impl ^ {7'b0,entry,22'b0};
    `else
        wire [29:0] actual = impl;
    `endif
    wire [29:0] expected = encode(future);
    assign bad = (encode(157'b0)!=0) ||
                 (recent(h)!=past[28:0]) ||
                 (actual!=expected) ||
                 (recent(actual)!=future[28:0]) ||
                 ((future[21:0]!={11{future[1:0]}}) && (actual!=future[29:0]));
endmodule
