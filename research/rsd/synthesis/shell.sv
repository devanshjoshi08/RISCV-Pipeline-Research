// Boundary follows E24. The saved histories arrive from the active list.
// The committed service bus and the BTB outputs are supplied externally.
module shell #(parameter integer NET=0) (
    input wire clk, rst,
    input wire [1:0] directions,
    input wire [1:0] btb_hit, is_cond, update_en,
    input wire [1:0] valid, miss, repair_cond, exec_taken,
    input wire [59:0] saved_h,
    output wire [29:0] fetch_h,
    output reg [29:0] history_q, output reg [1:0] direction_q
);
    `include "phase.svh"
    wire [1:0] en=btb_hit & is_cond & update_en;
    wire [1:0] y=direction_q & btb_hit;
    wire [29:0] predicted;
    generate
        if (NET==4) begin : fastest
            direct30 #(6) feedback(history_q,y[0],y[1],en[0],en[1],predicted);
        end else begin : standard
            ahead #(30,22,2,NET>=2?2:0,NET%2) feedback(history_q,y[0],y[1],en[0],en[1],predicted);
        end
    endgenerate
    wire [29:0] repaired[0:1];
    for(genvar i=0;i<2;i=i+1) begin : resolve
        wire [29:0] checkpoint=saved_h[30*i+:30];
        wire [29:0] advanced=phase_next(checkpoint,exec_taken[i],30,22,2,(NET>=2)?1:0);
        assign repaired[i]=repair_cond[i]?advanced:checkpoint;
    end
    assign fetch_h=(miss[1] && valid[1]) ? repaired[1] :
                   (miss[0] && valid[0]) ? repaired[0] : predicted;
    always @(posedge clk) begin
        history_q <= rst ? 30'b0 : fetch_h;
        direction_q <= rst ? 2'b0 : directions;
    end
endmodule
