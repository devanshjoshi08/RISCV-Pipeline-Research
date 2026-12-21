// Fixed PC zero. The two monitored bits use the same width-8 row fold
// as SoomRV's longest bank. No tag, table or short-bank signal is used.
module Preset(input wire [63:0] h, input wire y,
              output wire [63:0] successor, output logic [7:0] row);
    `include "append.svh"
    assign successor = tc_step64(h,y,1'b1);
    always_comb begin
        row = 0;
        for (integer j=0;j<64;j++) row[j%8] ^= h[j];
    end
endmodule
