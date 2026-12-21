from pathlib import Path
import sys
src=Path(sys.argv[1])/'src'
p=src/'Config.sv'
s=p.read_text()
key='`define BP_BASEP_ID_LEN 12'
assert s.count(key)==1
p.write_text(s.replace(key,key[:-2]+'11'))
p=src/'BranchPredictor.sv'
s=p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
edit('wire TAGE_taken;',"""wire tc_raw;
wire tc_use,tc_vote;
`ifdef VERILATOR
integer tc_rule;
initial begin
    if (!$value$plusargs("loop_rule=%d",tc_rule)) $fatal("loop mode");
    $display("TRIP %0d",tc_rule);
end
`else
localparam integer tc_rule=2;
`endif
wire tc_on=tc_rule!=0 && tc_use;
wire TAGE_taken=tc_on ? tc_vote : tc_raw;
wire tc_regular=OUT_predBr.valid && OUT_predBr.btype==BT_BRANCH && !OUT_predBr.dirOnly;
logic [31:0] tc_unmodified;
always_ff @(posedge clk)
    if (en1) tc_unmodified[IN_fetchID] <= OUT_predBr.btype==BT_BRANCH ? tc_raw : OUT_predBr.taken;
wire tc_previous=tc_unmodified[bpUpdateActive.fetchID];
Trip tc_trip (
    .clk(clk),.rst(rst),.lookup(IN_pcValid),.lookupKey(branchAddr[14:0]),
    .save(en1),.saveKey(pcRegNoInc[14:0]),.saveId(IN_fetchID),.regular(tc_regular),
    .savedDirection(OUT_predBr.taken),.flush(IN_mispr.taken),.badId(IN_mispr.fetchID),
    .train(bpUpdateActive.valid),.trainKey(IN_pcFileRData.pc[14:0]),.trainId(bpUpdateActive.fetchID),
    .actual(bpUpdateActive.branchTaken),.wrong(tc_previous!=bpUpdateActive.branchTaken),
    .full(tc_rule==2),.useLoop(tc_use),.direction(tc_vote)
);
`ifdef VERILATOR
always @(posedge clk) begin
    if (!rst && bpUpdateActive.valid && tc_previous!=bpFileRData.predTaken)
        $display("OVERRIDE %x %0d %0d %0d", IN_pcFileRData.pc,tc_previous,bpFileRData.predTaken,bpUpdateActive.branchTaken);
end
`endif
""")
edit('.OUT_predTaken(TAGE_taken)', '.OUT_predTaken(tc_raw)')
edit('.IN_writePred(bpFileRData.predTaken)', '.IN_writePred(tc_previous)')
p.write_text((Path(__file__).parent.parent/'trip.sv').read_text()+'\n'+s)
