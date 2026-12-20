    // Simulation-only tagged geometric control, no new predictions on the
    // original gshare path. History already exists in RSD.
    // Base = 512 x 2; tagged = 3 x 128 x (valid + 4 tag + 2 ctr + useful).
    typedef struct packed {
        logic v;
        logic [3:0] tagbits;
        logic [1:0] ctr;
        logic useful;
    } TaggedCell;
    TaggedCell banks[3][128];
    logic [1:0] baseTable[512];
    logic taggedDir[FETCH_WIDTH];
    int useTagged, taggedTrain, taggedAlloc, taggedHit;
    initial begin
        if (!$value$plusargs("TAGGED=%d",useTagged)) useTagged=0;
    end
    function automatic logic [9:0] masked(int bank, BranchGlobalHistoryPath hist);
        case(bank)
            0: return hist & 10'h003;
            1: return hist & 10'h01f;
            default: return hist;
        endcase
    endfunction
    function automatic logic [6:0] ti(int bank, AddrPath addr, BranchGlobalHistoryPath hist);
        logic [9:0] folded;
        folded=masked(bank,hist);
        return addr[8:2] ^ folded[6:0] ^ {4'b0,folded[9:7]};
    endfunction
    function automatic logic [3:0] tt(int bank, AddrPath addr, BranchGlobalHistoryPath hist);
        logic [9:0] folded;
        folded=masked(bank,hist);
        return addr[12:9] ^ folded[3:0] ^ folded[7:4] ^ {folded[9:8],2'b0};
    endfunction
    function automatic int longest(AddrPath addr, BranchGlobalHistoryPath hist);
        int match;
        match=-1;
        for (int b=0;b<3;b++) begin
            if (banks[b][ti(b,addr,hist)].v &&
                banks[b][ti(b,addr,hist)].tagbits==tt(b,addr,hist)) match=b;
        end
        return match;
    endfunction
    function automatic logic dirFor(AddrPath addr, BranchGlobalHistoryPath hist);
        int b;
        b=longest(addr,hist);
        if (b<0) return baseTable[addr[10:2]][1];
        return banks[b][ti(b,addr,hist)].ctr[1];
    endfunction
    task automatic trainTagged(input BranchResult result);
        int b,idx;
        AddrPath addr;
        BranchGlobalHistoryPath hist;
        logic oldDir,altDir,allocated;
        addr=result.brAddr;
        hist=result.globalHistory;
        b=longest(addr,hist);
        oldDir=dirFor(addr,hist);
        altDir=baseTable[addr[10:2]][1];
        taggedTrain++;
        if (b<0) begin
            baseTable[addr[10:2]]=applyOutcome(baseTable[addr[10:2]],result.execTaken);
        end else begin
            taggedHit++;
            for (int j=0;j<b;j++) begin
                idx=ti(j,addr,hist);
                if (banks[j][idx].v && banks[j][idx].tagbits==tt(j,addr,hist))
                    altDir=banks[j][idx].ctr[1];
            end
            idx=ti(b,addr,hist);
            banks[b][idx].ctr=applyOutcome(banks[b][idx].ctr,result.execTaken);
            if (altDir!=oldDir) banks[b][idx].useful=(oldDir==result.execTaken);
        end
        if (oldDir!=result.execTaken) begin
            allocated=0;
            for (int j=b+1;j<3;j++) begin
                idx=ti(j,addr,hist);
                if (!allocated && !banks[j][idx].useful) begin
                    banks[j][idx]={1'b1,tt(j,addr,hist),result.execTaken ? 2'b10 : 2'b01,1'b0};
                    taggedAlloc++;
                    allocated=1;
                end
            end
            if (!allocated) begin
                for (int j=b+1;j<3;j++) banks[j][ti(j,addr,hist)].useful=0;
            end
        end
    endtask
    // Snapshot all predictions before processing any concurrent training.
    // Training uses current providers in lane order, not the fetch snapshots.
    always @(posedge port.clk) begin
        if (port.rst) begin
            baseTable[resetIndex[8:0]]=2'b10;
            for (int i=0;i<3;i++) banks[i][resetIndex[6:0]]='0;
            taggedTrain=0;
            taggedHit=0;
            taggedAlloc=0;
            for (int i=0;i<FETCH_WIDTH;i++) taggedDir[i]<=0;
        end else if (useTagged!=0) begin
            for (int i=0;i<FETCH_WIDTH;i++)
                taggedDir[i]<=dirFor(pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);
            for (int i=0;i<INT_ISSUE_WIDTH;i++)
                if (port.brResult[i].valid && port.brResult[i].isCondBr)
                    trainTagged(port.brResult[i]);
        end
    end
    final $display("TAGSTATS %0d %0d %0d %0d",useTagged,taggedTrain,taggedHit,taggedAlloc);
