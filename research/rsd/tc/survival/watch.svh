// Passive, pre-edge stamps. One stamp per enabled lookup and fetch ID.
logic[31:0] lifeTick;
typedef struct packed {
    logic[31:0] tick;
    logic[30:0] pc;
    logic[63:0] hist;
    logic[50:0] keys;
} LifeRead;
LifeRead lifeRead, lifeStored[31:0], lifeReturned;
wire[50:0] lifeKeys={tagePredictor.writeHashes[2],tagePredictor.writeTags[2],
                     tagePredictor.writeHashes[1],tagePredictor.writeTags[1],
                     tagePredictor.writeHashes[0],tagePredictor.writeTags[0]};
always_ff @(posedge clk) begin
    if (rst) lifeTick<=1;
    else begin
        lifeTick<=lifeTick+1;
        if (IN_pcValid) lifeRead<=LifeRead'{lifeTick,branchAddr,lookupHistory,
            {tagePredictor.predHashes[2],tagePredictor.predTags[2],
             tagePredictor.predHashes[1],tagePredictor.predTags[1],
             tagePredictor.predHashes[0],tagePredictor.predTags[0]}};
        if (en1) lifeStored[IN_fetchID]<=lifeRead;
        if (bpFileRE) lifeReturned<=lifeStored[bpFileRAddr];
        if (bpUpdateActive.valid) begin
            assert (lifeReturned.pc==IN_pcFileRData.pc && lifeReturned.hist==bpFileRData.history);
            assert (lifeReturned.tick>0 && lifeReturned.tick<lifeTick);
            if (tc_train) assert (lifeReturned.keys==lifeKeys && lifeReturned.hist==updHistory);
            $display("L %x %x %x %x %x %x %x",lifeTick,lifeReturned.tick,IN_pcFileRData.pc,
                updHistory,bpFileRData.tageID,
                {bpUpdateActive.fetchOffs,tc_train,tc_previous,bpFileRData.altPred,bpFileRData.predTaken,bpUpdateActive.branchTaken},lifeKeys);
        end
    end
end
for (genvar k=1;k<=3;k++) begin: life
    wire[7:0] writeRow=tagePredictor.writeHashes[k-1];
    wire[8:0] writeTag=tagePredictor.writeTags[k-1];
    wire[8:0] outgoing=tagePredictor.instrument[k].tage.tag[writeRow];
    wire signBit=tagePredictor.instrument[k].tage.counters.pred[writeRow];
    wire live=tagePredictor.instrument[k].tage.resetIdx[8];
    always @(posedge clk) if (!rst && live && tagePredictor.instrument[k].tage.counters.IN_writeEn &&
            tagePredictor.instrument[k].tage.counters.IN_writeInit) begin
        assert (bpUpdateActive.valid && tagePredictor.doAlloc[k] && tagePredictor.avail[k]);
        $display("A %x %0d %x %x %x %x %x",lifeTick,k,writeRow,writeTag,outgoing,signBit,IN_pcFileRData.pc);
    end
end
