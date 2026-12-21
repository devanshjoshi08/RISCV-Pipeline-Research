// Read-only observation using upstream Top_tb's PD->DE->RN map and retire guard.
import "DPI-C" function void tc_commit(input int pc, insn, rd, value, taken, target, retired);
import "DPI-C" function void tc_redirect(input int br, mem, trap);
PD_Instr tc_pd[`DEC_WIDTH], tc_de[`DEC_WIDTH], tc_sq[1<<$bits(SqN)];
logic [31:0] tc_phy[1<<$bits(RFTag)];
always @(negedge clk) begin
    if (!rst && en) begin
        for (int i=0; i<NUM_RF_WRITES; i++)
            if (RF_writeEnable[i]) tc_phy[RF_writeAddress[i]] = RF_writeData[i];
        for (int i=0; i<`DEC_WIDTH; i++) begin
            if (comUOps[i].valid && !mispredFlush) begin
                automatic PD_Instr inst = tc_sq[comUOps[i].sqN];
                automatic Tag tag = comUOps[i].tagDst;
                automatic logic [31:0] value = tag[$bits(Tag)-1] ?
                    32'($signed(RFTag'(tag))) : tc_phy[RFTag'(tag)];
                tc_commit({inst.pc,1'b0},inst.instr,32'(comUOps[i].rd),value,32'(inst.predTaken),
                          {inst.predTarget,1'b0},32'(ROB_perfcInfo.validRetire[i]));
            end
        end
        if (branch.taken)
            tc_redirect(32'(BS_PERFC_branchMispr),32'(branch.cause==FLUSH_MEM_ORDER),32'(branch.cause==FLUSH_ORDERING));
        if (!branch.taken) begin
            for (int i=0; i<`DEC_WIDTH; i++) begin
                if (RN_uop[i].valid) tc_sq[RN_uop[i].sqN]=tc_de[i];
                if (!RN_stall && frontendEn) begin
                    tc_de[i]=tc_pd[i];
                    tc_pd[i]=PD_instrs[i];
                end
            end
        end
    end
end
