// Simulation-only. The sampled allocation is the one present BEFORE the lookup edge.
typedef struct packed {
    logic[31:0] epoch;
    logic[30:0] pc;
    logic[63:0] hist;
    logic[2:0] offs;
    logic dir;
    logic[8:0] tag;
} Owner;
typedef struct packed {
    Owner owner;
    logic[31:0] tick;
    logic[30:0] pc;
    logic[63:0] hist;
    logic[7:0] row;
    logic[8:0] tag;
    logic matchTag;
    logic initRead;
    logic changeRead;
    logic rawVote;
} Use;
logic[31:0] tc_tick;
Use atRead[5:0], saved[31:0], delayed;
Owner incumbent[5:0], atOriginal[5:0];
logic[7:0] requested[5:0];
logic[8:0] requestedTag[5:0];
wire[63:0] doubleWrites [5:0];
wire[63:0] totalWrites [5:0];

assign atRead[0]='0;
assign incumbent[0]='0;
assign atOriginal[0]='0;
assign requested[0]='0;
assign requestedTag[0]='0;
for(genvar k=1;k<6;k++) begin: observe_tags
    Owner owners[0:255];
    wire [7:0] rr=tagePredictor.predHashes[k-1];
    wire [7:0] wr=tagePredictor.writeHashes[k-1];
    wire [8:0] rt=tagePredictor.predTags[k-1];
    wire [8:0] wt=tagePredictor.writeTags[k-1];
    wire [8:0] scan=tagePredictor.instrument[k].tage.resetIdx;
    wire [8:0] present=tagePredictor.instrument[k].tage.tag[rr];
    wire busy=tagePredictor.instrument[k].tage.counters.write_r.valid &&
        tagePredictor.instrument[k].tage.counters.write_r.addr==rr;
    wire active=tagePredictor.instrument[k].tage.counters.IN_writeEn;
    wire init=tagePredictor.instrument[k].tage.counters.IN_writeInit;
    wire[1:0] temp=tagePredictor.instrument[k].tage.counters.writeTempReg;
    wire taken=tagePredictor.instrument[k].tage.counters.write_r.taken;
    wire willInit=tagePredictor.instrument[k].tage.counters.write_r.init;
    wire held=(!taken && temp==0) || (taken && temp==3);
    wire stored=tagePredictor.instrument[k].tage.counters.pred[rr];
    wire nextVote=willInit ? taken : held ? stored : (taken ? temp>=1 : temp==3);
    wire oldVote=willInit ? taken : (taken ? temp>=1 : temp==3);
    longint unsigned discrepancies;
    always @(posedge clk)
        if (!rst && scan[8] && IN_pcValid && busy && nextVote!=oldVote)
            discrepancies<=discrepancies+1;
    final $display("D %0d %0d",k,discrepancies);
    assign requested[k]=wr;
    assign requestedTag[k]=wt;
    assign incumbent[k]=owners[wr];
    assign atOriginal[k]=owners[delayed.row];
    assign doubleWrites[k]=tagePredictor.instrument[k].tage.counters.consecutive;
    assign totalWrites[k]=tagePredictor.instrument[k].tage.counters.writes;
    always_ff @(posedge clk) begin
        if (!rst) begin
            if (!scan[8]) owners[scan[7:0]]<='0;
            else begin
                if (IN_pcValid) begin
                    assert (owners[rr].tag==present);
                    atRead[k]<=Use'{rawVote:tagePredictor.instrument[k].tage.counters.pred[rr],owner:owners[rr],tick:tc_tick,pc:branchAddr,hist:lookupHistory,
                        row:rr,tag:rt,matchTag:rt==present,initRead:busy && willInit,
                        changeRead:busy && nextVote!=tagePredictor.instrument[k].tage.counters.pred[rr]};
                end
                if (bpUpdateActive.valid)
                    assert (owners[wr].tag==tagePredictor.instrument[k].tage.tag[wr]);
                if (active && init) begin
                    assert (bpUpdateActive.valid && tagePredictor.doAlloc[k] && tagePredictor.avail[k]);
                    owners[wr]<=Owner'{epoch:tc_tick,pc:IN_pcFileRData.pc,hist:updHistory,
                            offs:bpUpdateActive.fetchOffs,dir:bpUpdateActive.branchTaken,tag:wt};
                end
            end
        end
    end
end
assign doubleWrites[0]=tagePredictor.basePredictor.consecutive;
assign totalWrites[0]=tagePredictor.basePredictor.writes;
always_ff @(posedge clk) begin
    if (rst) tc_tick<=1;
    else begin
        tc_tick<=tc_tick+1;
        if (en1) begin
            saved[IN_fetchID]<=atRead[TAGE_tageID[2:0]];
            assert(TAGE_tageID<=5);
            if (TAGE_tageID!=0) assert(atRead[TAGE_tageID[2:0]].matchTag && atRead[TAGE_tageID[2:0]].rawVote==tc_raw);
        end
        if (bpFileRE) delayed<=saved[bpFileRAddr];
        if (bpUpdateActive.valid) begin
            automatic integer i=int'(bpFileRData.tageID);
            assert (i>=0 && i<=5);
            if (i==0) $display("B %x %x", IN_pcFileRData.pc,
                {bpUpdateActive.fetchOffs,tc_previous,bpFileRData.predTaken,bpUpdateActive.branchTaken});
            else begin
                assert(delayed.matchTag);
                assert(delayed.hist==bpFileRData.history);
                assert(delayed.pc==IN_pcFileRData.pc);
                $display("P %0d %x %x %x %x %x %x %x %x %x %x %x %x %x %x",i,delayed.tick,
                    delayed.pc,delayed.hist,{delayed.row,delayed.tag},delayed.owner.epoch,
                    delayed.owner.pc,delayed.owner.hist,tc_tick,updHistory,{requested[i],requestedTag[i]},
                    atOriginal[i].epoch,incumbent[i].epoch,incumbent[i].tag,
                    {delayed.rawVote,delayed.owner.offs,delayed.owner.dir,bpUpdateActive.fetchOffs,
                     bpFileRData.predOffs,bpFileRData.isRegularBranch,bpFileRData.pred,
                     tc_train,tc_previous,bpFileRData.altPred,bpFileRData.predTaken,
                     bpUpdateActive.branchTaken,delayed.initRead,delayed.changeRead});
            end
        end
    end
end
final for (integer i=0;i<6;i++)
    $display("W %0d %0d %0d",i,totalWrites[i],doubleWrites[i]);
