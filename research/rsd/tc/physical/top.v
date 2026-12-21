module predictor(clk,rst,reset_index,pc_out,rw_pc,rename_pc,btb0,btb1,redirect_rw,redirect_rename,
                 begin_stall,reg_stall,capture,enqueue,dispatch_idx,issue_idx,
                 service,update_pc,update_h,taken,btb_hit,is_cond,update_en,valid,miss,
                 repair_cond,exec_taken,history_q,direction_q);
    input clk,rst;
    input [8:0] reset_index;
    input [31:0] pc_out,rw_pc,rename_pc,btb0,btb1;
    input redirect_rw,redirect_rename,begin_stall,reg_stall;
    input [1:0] capture,enqueue;
    input [7:0] dispatch_idx,issue_idx;
    input service,taken;
    input [31:0] update_pc;
    input [29:0] update_h;
    input [1:0] btb_hit,is_cond,update_en,valid,miss,repair_cond,exec_taken;
    output [29:0] history_q;
    output [1:0] direction_q;
    wire [31:0] fetch_pc;
    wire [59:0] saved_h;
    wire [1:0] directions,effective;
    wire [29:0] fetch_h;
    CompactDirection lookup(.clk(clk),.rst(rst),.reset_index(reset_index),.fetch_pc(fetch_pc),
        .fetch_h(fetch_h),.directions(directions),.service(service),.update_pc(update_pc),
        .update_h(update_h),.taken(taken));
    shell controller(.clk(clk),.rst(rst),.directions(directions),.btb_hit(btb_hit),.is_cond(is_cond),
        .update_en(effective),.valid(valid),.miss(miss),.repair_cond(repair_cond),
        .exec_taken(exec_taken),.saved_h(saved_h),.fetch_h(fetch_h),.history_q(history_q),
        .direction_q(direction_q));
    glue frontend(.clk(clk),.rst(rst),.btb_hit(btb_hit),.is_cond(is_cond),.update_en(update_en),
        .direction_q(direction_q),.history_q(history_q),.pc_out(pc_out),.rw_pc(rw_pc),.rename_pc(rename_pc),
        .btb0(btb0),.btb1(btb1),.redirect_rw(redirect_rw),.redirect_rename(redirect_rename),
        .begin_stall(begin_stall),.reg_stall(reg_stall),.capture(capture),.enqueue(enqueue),
        .dispatch_idx(dispatch_idx),.issue_idx(issue_idx),.effective(effective),.fetch_pc(fetch_pc),
        .saved_h(saved_h));
endmodule
