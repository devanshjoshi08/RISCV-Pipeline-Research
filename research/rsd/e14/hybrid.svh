    // Tournament baseline. Run with the same registered prediction path
    // and one training record per service edge as E12 tagged.
    PHT_EntryPath localDir[512], globalDir[1024], chooseGlobal[512];
    int hybridMode, disagree, updated, favoredGlobal;
    initial begin
        if (!$value$plusargs("HYBRID=%d",hybridMode)) hybridMode=0;
        $display("HYBRID %0d",hybridMode);
    end
    function automatic logic [1:0] bothDirs(AddrPath pc, BranchGlobalHistoryPath hist);
        return {globalDir[pc[11:2]^hist][1],localDir[pc[10:2]][1]};
    endfunction
    function automatic logic chosenDir(AddrPath pc, BranchGlobalHistoryPath hist);
        logic [1:0] dirs;
        dirs=bothDirs(pc,hist);
        return dirs[chooseGlobal[pc[10:2]][1]];
    endfunction
    task automatic trainBoth(input BranchResult br);
        logic [8:0] l;
        logic [9:0] g;
        l=br.brAddr[10:2];
        g=br.brAddr[11:2]^br.globalHistory;
        updated++;
        localDir[l]=applyOutcome(localDir[l],br.execTaken);
        globalDir[g]=applyOutcome(globalDir[g],br.execTaken);
        if (br.savedProvider[0]!=br.savedProvider[1]) begin
            disagree++;
            if (br.savedProvider[1]==br.execTaken) favoredGlobal++;
            chooseGlobal[l]=applyOutcome(chooseGlobal[l],br.savedProvider[1]==br.execTaken);
        end
    endtask
    final $display("HYBRID_STATS %0d %0d %0d",updated,disagree,favoredGlobal);
