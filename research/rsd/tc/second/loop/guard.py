"""Retain older wraparound records and retire lost training requests."""
from pathlib import Path
import subprocess,sys
subprocess.run([sys.executable,'-B',Path(__file__).with_name('patch.py'),sys.argv[1]],check=True)
p=Path(sys.argv[1])/'src/BranchPredictor.sv'
s=p.read_text()
def edit(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
edit('logic updFIFO_deq;',"""logic updFIFO_deq;
wire tc_room;
`ifdef VERILATOR
always @(posedge clk)
    if (!rst && IN_bpUpdate.valid && !tc_room) $display("AUDIT FIFO");
`endif""")
edit('.OUT_ready(),','.OUT_ready(tc_room),')
edit('input logic train, actual, wrong, full,','''input logic retire, lost, train, actual, wrong, full,
    input logic [4:0] lostId,''')
edit('.train(tc_train),','''.retire(bpUpdateActive.valid),.lost(IN_bpUpdate.valid && !tc_room),
    .lostId(IN_bpUpdate.fetchID),.train(tc_train),''')
edit('if (train) pending[trainId].valid<=0;', '''if (retire) pending[trainId].valid<=0;
            if (lost) pending[lostId].valid<=0;''')
edit("if (5'(i[4:0]-badId) <= 5'(saveId-badId))", """if (i[4:0]==badId || (save && i[4:0]==saveId) ||
                        5'(i[4:0]-badId) < 5'(saveId-badId))""")
p.write_text(s)
