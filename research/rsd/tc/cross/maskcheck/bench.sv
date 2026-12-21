// Only one prediction in flight. Read and training share the same pre-outcome history.
module bench(
    input wire clk, rst, read_en, train_en,
    input wire [1:0] mode,
    input wire [30:0] pc,
    input wire [63:0] hist,
    input wire [3:0] id_in,
    input wire y, pred_in, alt_in,
    output wire [3:0] id,
    output wire pred, alt,
    output wire [5:0] hit, vote, alloc,
    output wire [16:0] read_key[4:0], train_key[4:0],
    output wire same
);
WindowPredictor dut(
    .tc_window(mode), .clk(clk), .rst(rst),
    .IN_predValid(read_en), .IN_predAddr(pc), .IN_predHistory(hist),
    .OUT_predTageID(id), .OUT_altPred(alt), .OUT_predTaken(pred),
    .IN_writeValid(train_en), .IN_writeAddr(pc), .IN_writeHistory(hist),
    .IN_writeTageID(id_in), .IN_writeTaken(y),
    .IN_writeAltPred(alt_in), .IN_writePred(pred_in)
);
assign hit=dut.valid;
assign vote=dut.predictions;
assign alloc=dut.doAlloc;
wire [3:0] ref_id;
wire ref_pred, ref_alt;
TagePredictor stock(
    .clk(clk), .rst(rst),
    .IN_predValid(read_en), .IN_predAddr(pc), .IN_predHistory(hist),
    .OUT_predTageID(ref_id), .OUT_altPred(ref_alt), .OUT_predTaken(ref_pred),
    .IN_writeValid(train_en && mode==0), .IN_writeAddr(pc), .IN_writeHistory(hist),
    .IN_writeTageID(id_in), .IN_writeTaken(y),
    .IN_writeAltPred(alt_in), .IN_writePred(pred_in)
);
wire [4:0] same_key;
for(genvar i=0;i<5;i++) begin
    assign read_key[i]={dut.predTags[i],dut.predHashes[i]};
    assign train_key[i]={dut.writeTags[i],dut.writeHashes[i]};
    assign same_key[i]=(read_key[i]=={stock.predTags[i],stock.predHashes[i]}) &&
                      (train_key[i]=={stock.writeTags[i],stock.writeHashes[i]});
end
assign same= (&same_key) && (id==ref_id) && (pred==ref_pred) && (alt==ref_alt) &&
             (stock.valid==hit) && (stock.predictions==vote) &&
             (stock.doAlloc==alloc) && (stock.avail==dut.avail);
endmodule
