    // Join integer writeback and successful retirement by dynamic serial and PC.
    FetchUnitTypes::BranchResult observed[1024];
    int rCond, rWrong, rTarget, rJump, rJumpWrong, missing;
    always @(posedge clk) begin : observeRetirement
        int sid;
        if (rstOut) begin
            rCond=0; rWrong=0; rTarget=0; rJump=0; rJumpWrong=0; missing=0;
        end else begin
            for (int i=0;i<2;i++) begin
                if (main.main.core.intRwStage.brResult[i].valid) begin
                    sid=main.main.core.intRwStage.pipeReg[i].opId.sid;
                    observed[sid]=main.main.core.intRwStage.brResult[i];
                end
            end
            for (int i=0;i<2;i++) begin
                if (main.main.core.cmStage.commit[i] && main.main.core.cmStage.alReadData[i].isBranch) begin
                    sid=main.main.core.cmStage.alReadData[i].opId.sid;
                    if (!observed[sid].valid || observed[sid].brAddr!=main.main.core.cmStage.alReadData[i].pc) missing++;
                    else if (observed[sid].isCondBr) begin
                        rCond++;
                        if (observed[sid].predTaken!=observed[sid].execTaken) rWrong++;
                        else if (observed[sid].mispred) rTarget++;
                    end else begin
                        rJump++;
                        if (observed[sid].mispred) rJumpWrong++;
                    end
                    observed[sid].valid=0;
                end
            end
        end
    end
    final $display("RETIRE_STATS %0d %0d %0d %0d %0d %0d",rCond,rWrong,rTarget,rJump,rJumpWrong,missing);
