module append(input wire [63:0] history, input wire y, output wire [63:0] updated);
    `include "append.svh"
    assign updated = tc_step64(history,y,1'b1);
endmodule
module project(input wire [63:0] history, output wire [31:0] updated);
    `include "project.svh"
    assign updated = tc_project32(history);
endmodule
