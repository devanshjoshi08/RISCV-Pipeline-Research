// Explicit two-lane adjacent next-PC choice plus a checkpoint-only IQ slice.
// branch service arbitration, execution, scheduling and the BTB remain external.
module glue(
    input clk, rst,
    input [1:0] btb_hit,is_cond,update_en,direction_q,
    input [29:0] history_q,
    input [31:0] pc_out, rw_pc, rename_pc, btb0, btb1,
    input redirect_rw, redirect_rename,
    input begin_stall, reg_stall,
    input [1:0] capture, enqueue,
    input [7:0] dispatch_idx, issue_idx,
    output [1:0] effective,
    output [31:0] fetch_pc,
    output [59:0] saved_h
);
    wire [1:0] taken = btb_hit & (~is_cond | direction_q);
    wire [1:0] selected = taken & update_en;
    assign effective[0] = update_en[0];
    // The controller already stops on a taken conditional.
    assign effective[1] = update_en[1] && !(selected[0] && !is_cond[0]);
    assign fetch_pc = redirect_rw ? rw_pc :
                      redirect_rename ? rename_pc :
                      selected[0] ? btb0 :
                      selected[1] ? btb1 : pc_out;
    reg [29:0] stall_h;
    reg [29:0] packet [0:1];
    reg [29:0] iq [0:15];
    reg [29:0] result [0:1];
    always @(posedge clk) begin
        if (rst) stall_h <= 0;
        else if (begin_stall) stall_h <= history_q;
        for (integer lane=0;lane<2;lane=lane+1) begin
            if (capture[lane]) packet[lane] <= reg_stall ? stall_h : history_q;
            if (enqueue[lane]) iq[dispatch_idx[4*lane+:4]] <= packet[lane];
            result[lane] <= iq[issue_idx[4*lane+:4]];
        end
    end
    assign saved_h = {result[1], result[0]};
endmodule
