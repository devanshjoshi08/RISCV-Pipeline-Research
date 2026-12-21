// Append inside Core after monitor.svh. Observe the first goal instruction only.
typedef struct packed {
    logic valid, executed, direction, miss;
    Tag tag;
    RegNm rd;
    FetchID_t fid;
    FetchOff_t offs;
    logic [31:0] pc;
} TC_Check;
TC_Check tc_check[1<<$bits(SqN)];
integer tc_checked, tc_checked_cond, tc_checked_wrong, tc_last_sq;
logic tc_done;
always @(negedge clk) begin
    if (rst) begin
        tc_done = 0;
        tc_checked = 0;
        tc_checked_cond = 0;
        tc_checked_wrong = 0;
        tc_last_sq = -1;
        for (int i=0; i<(1<<$bits(SqN)); i++) tc_check[i]='0;
    end
    else if (en && !tc_done) begin
        automatic logic updated = 0;
        for (int i=0; i<`DEC_WIDTH; i++) begin
            if (!tc_done && comUOps[i].valid && !mispredFlush) begin
                automatic SqN s = comUOps[i].sqN;
                automatic TC_Check q = tc_check[s];
                automatic PD_Instr pd = tc_sq[s];
                if (!q.valid || !pd.valid || pd.is16bit || comUOps[i].compressed ||
                    !ROB_perfcInfo.validRetire[i] || q.tag != comUOps[i].tagDst ||
                    q.rd != comUOps[i].rd || q.fid != pd.fetchID ||
                    q.offs != (FetchOff_t'(pd.pc) + FetchOff_t'(1)))
                    $fatal(1,"TC rename mismatch at %0d sq=%0d pc=%h",tc_checked,s,{pd.pc,1'b0});
                if (tc_checked != 0 && s != SqN'(tc_last_sq+1))
                    $fatal(1,"TC non-sequential sq at %0d",tc_checked);
                tc_last_sq = 32'(s);
                if (pd.instr[6:0] == 7'h63) begin
                    if (!q.executed || q.pc != ({pd.pc,1'b0} + 32'd2) ||
                        q.direction != pd.predTaken || !comUOps[i].isBranch ||
                        !ROB_bpUpdate.valid || updated || ROB_bpUpdate.fetchID != q.fid ||
                        ROB_bpUpdate.fetchOffs != q.offs ||
                        q.miss != (q.direction != ROB_bpUpdate.branchTaken))
                        $fatal(1,"TC conditional mismatch at %0d sq=%0d pc=%h",tc_checked,s,{pd.pc,1'b0});
                    updated = 1;
                    tc_checked_cond++;
                    if (q.miss) tc_checked_wrong++;
                end
                else if (q.executed) $fatal(1,"TC unexpected conditional at %0d",tc_checked);
                tc_check[s].valid = 0;
                tc_checked++;
                if ({pd.pc,1'b0} == 32'h1004) tc_done = 1;
            end
        end
        if (!tc_done && updated != ROB_bpUpdate.valid) $fatal(1,"TC unmatched ROB BP update");
        for (int i=0; i<NUM_BRANCH_PORTS; i++) begin
            automatic EX_UOp u = LD_uop[i];
            if (u.valid && u.fu == FU_BRANCH &&
                (!branch.taken || $signed(u.sqN - branch.sqN) <= 0) &&
                (u.opcode==BR_BEQ || u.opcode==BR_BNE || u.opcode==BR_BLT ||
                 u.opcode==BR_BGE || u.opcode==BR_BLTU || u.opcode==BR_BGEU)) begin
                tc_check[u.sqN].executed = 1;
                tc_check[u.sqN].direction = u.bpi.taken;
                tc_check[u.sqN].pc = u.pc;
                tc_check[u.sqN].miss = branchProvs[i].taken;
            end
        end
        if (!branch.taken) begin
            for (int i=0; i<`DEC_WIDTH; i++) begin
                if (RN_uop[i].valid) begin
                    automatic SqN s = RN_uop[i].sqN;
                    tc_check[s] = '0;
                    tc_check[s].valid = 1;
                    tc_check[s].tag = RN_uop[i].tagDst;
                    tc_check[s].rd = RN_uop[i].rd;
                    tc_check[s].fid = RN_uop[i].fetchID;
                    tc_check[s].offs = RN_uop[i].fetchOffs;
                end
            end
        end
    end
end
final begin
    $display("TC_CHECK retired=%0d cond=%0d errors=%0d done=%0d",tc_checked,tc_checked_cond,tc_checked_wrong,tc_done);
    if (!tc_done) $fatal(1,"TC missing terminal retirement");
end
