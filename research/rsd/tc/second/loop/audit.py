"""Add passive monitors to the main patched implementation."""
from pathlib import Path
import subprocess,sys
subprocess.run([sys.executable,'-B',Path(__file__).with_name('patch.py'),sys.argv[1]],check=True)
p=Path(sys.argv[1])/'src/BranchPredictor.sv'
s=p.read_text()
assert s.count('.OUT_ready(),')==1
s=s.replace('logic updFIFO_deq;',"""logic updFIFO_deq;
wire tc_room;
always @(posedge clk) begin
    if (!rst && IN_bpUpdate.valid && !tc_room) $display("AUDIT FIFO");
end""").replace('.OUT_ready(),','.OUT_ready(tc_room),')
s=s.replace('if (flush) begin','''if (flush) begin
                if (!save && saveId!=badId && pending[saveId].valid)
                    $display("AUDIT BOUNDARY %0d", train && trainId==saveId);
                if (pending[badId].valid) $display("AUDIT FLUSH");''')
p.write_text(s)
