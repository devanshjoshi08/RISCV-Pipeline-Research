// On recovery lookupHistory equals recHistory. The shared update cone
// already makes this selection, so the enable is just valid || recovery.
module Live #(parameter WIDTH=7)(
    input wire clk, rst, pc_valid, recovery,
    input wire [WIDTH-1:0] updated,
    output reg [WIDTH-1:0] history
);
always @(posedge clk)
    if (rst) history <= 0;
    else if (pc_valid || recovery) history <= updated;
endmodule
