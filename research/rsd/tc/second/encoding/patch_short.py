"""Optional second pass after patch.py, on the same disposable SoomRV tree."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve()/'src'
bp=src/'BranchPredictor.sv'
tp=src/'TagePredictor.sv'
b=bp.read_text()
t=tp.read_text()
mode='tc_p12_enabled = $test$plusargs("tc_p12");'
assert b.count(mode)==1 and b.count(' = tc_step64(')==5
b=b.replace(mode,mode[:-1]+' || $test$plusargs("tc_short");')
assert 'parameter NUM_STAGES=`TAGE_STAGES,' in t and 'parameter FACTOR=2,' in t
assert 'parameter BASE=`TAGE_BASE,' in t and 'tc_project32' not in t
before='reg[HASH_SIZE-1:0] predHashes[NUM_STAGES-2:0];'
assert t.count(before)==1
for op,var in [('IN_predHistory','tc_pred_view'),('IN_writeHistory','tc_write_view')]:
    assert t.count(op+'[')==3
    t=t.replace(op+'[',var+'[i][')
views="""`ifdef VERILATOR
logic tc_short_enabled;
initial begin
    tc_short_enabled = $test$plusargs("tc_short");
    $display("TC_SHORT W=32 K=24 P=12 enabled=%0d", tc_short_enabled);
end
`else
localparam logic tc_short_enabled = 1'b1;
`endif
""" + (here/'project.svh').read_text() + """
wire [63:0] tc_pred_view[NUM_STAGES-2:0];
wire [63:0] tc_write_view[NUM_STAGES-2:0];
for (genvar tc_i=0; tc_i<NUM_STAGES-1; tc_i=tc_i+1) begin : tc_views
    if (tc_i==3) begin : tc_32
        assign tc_pred_view[tc_i] = tc_short_enabled ?
            {IN_predHistory[63:32],tc_project32(IN_predHistory)} : IN_predHistory;
        assign tc_write_view[tc_i] = tc_short_enabled ?
            {IN_writeHistory[63:32],tc_project32(IN_writeHistory)} : IN_writeHistory;
    end else begin : tc_unmodified
        assign tc_pred_view[tc_i] = IN_predHistory;
        assign tc_write_view[tc_i] = IN_writeHistory;
    end
end
"""
t=t.replace(before,views+'\n'+before)
bp.write_text(b)
tp.write_text(t)
print('Added +tc_short (implies +tc_p12) to both read and training hashes at the 32-bit tap.')
