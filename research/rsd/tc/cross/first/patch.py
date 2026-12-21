"""In the guarded variant enable a subset of the suppression for exactly one service cycle."""
from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
subprocess.run([sys.executable,'-B',here.parent/'guard/patch.py',root],check=True)
p=root/'src/TageTable.sv'
s=p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)
edit('IN_writeUpdate && tag[IN_writeAddr] == IN_writeTag','IN_writeUpdate && !(tc_fire && tc_enable[0])')
edit('IN_writeUseful && tag[IN_writeAddr] == IN_writeTag','IN_writeUseful && !(tc_fire && tc_enable[1])')
a=s.index('longint unsigned skips;')
b=s.index('endmodule',a)
s=s[:a]+"""integer tc_when,tc_enable;
logic[31:0] tc_tick;
initial begin
    if (!$value$plusargs("when=%d",tc_when)) $fatal("missing request");
    if (!$value$plusargs("change=%d",tc_enable)) $fatal("missing mask");
end
wire tc_mismatch = !rst && resetIdx[$clog2(SIZE)] && IN_writeValid && IN_writeUpdate &&
    (tag[IN_writeAddr]!=IN_writeTag);
wire tc_fire = tc_mismatch && tc_tick==tc_when;
always_ff @(posedge clk) begin
    if (rst) tc_tick<=1;
    else tc_tick<=tc_tick+1;
    if (tc_mismatch)
        $display("STALE %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",tc_tick,
         IN_writeAddr,IN_writeTag,tag[IN_writeAddr],tc_fire?tc_enable:0,
         {counters.pred[IN_writeAddr],counters.hist[IN_writeAddr]},
         useful[IN_writeAddr],IN_writeUseful,IN_writeCorrect,IN_writeTaken);
end
"""+s[b:]
p.write_text(s)
p=root/'src/TagePredictor.sv'
s=p.read_text()
a=s.index('reg[7:0] random;')
s=s[:a]+"""integer tc_when;
integer tc_t;
initial if (!$value$plusargs("when=%d",tc_when)) $fatal("missing");
always_ff @(posedge clk) begin
    if (rst) tc_t<=1;
    else tc_t<=tc_t+1;
    if (!rst && tc_t==tc_when) begin
        assert(IN_writeValid);
        $display("TARGET %0d %0d %0d %x",tc_t,IN_writeTageID,IN_writeAddr,IN_writeHistory);
    end
end
"""+s[a:]
p.write_text(s)
