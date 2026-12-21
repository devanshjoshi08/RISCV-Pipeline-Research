"""Observe the selected row and every lookup output in the Rectpack ablation."""
from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
subprocess.run([sys.executable,'-B',here/'patch.py',sys.argv[1]],check=True)
p=Path(sys.argv[1])/'src/TagePredictor.sv'
s=p.read_text()
before='i < NUM_STAGES; i=i+1) begin\n\n        TageTable'
assert s.count(before)==1
s=s.replace(before,'i < NUM_STAGES; i=i+1) begin: seen\n\n        TageTable')
s=s.replace('endmodule',"""wire [1:0] rvalue={seen[3].tage.counters.pred[191],seen[3].tage.counters.hist[191]};
wire [8:0] rtag=seen[3].tage.tag[191];
wire rwrite=seen[3].tage.counters.IN_writeEn && writeHashes[2]==191;
wire rhit=IN_predValid && predHashes[2]==191;
always @(posedge clk) if (!rst) begin
    if (tc_t>=tc_when-24 && tc_t<=tc_when+10000) begin
        $display("TRACK %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",tc_t,
            rvalue,rtag,seen[3].tage.useful[191],rwrite,IN_writeValid,IN_writeAddr,writeHashes[2],writeTags[2],
            IN_writeTageID,IN_writeTaken,doAlloc[3],IN_predValid,IN_predAddr,predHashes[2],predTags[2],rhit,
            valid[3],predictions[3],OUT_predTageID,OUT_predTaken,OUT_altPred);
    end
end
endmodule""")
p.write_text(s)
