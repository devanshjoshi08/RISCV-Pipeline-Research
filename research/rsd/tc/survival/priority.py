"""Second independent capture of the loop selector, including vote agreements."""
from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])
subprocess.run([sys.executable,'-B',here/'patch.py',root],check=True)
p=root/'src/BranchPredictor.sv'
s=p.read_text()
mark='// Branch Target Updates'
assert s.count(mark)==1
p.write_text(s.replace(mark,"""logic[31:0] lifeLoop;
always_ff @(posedge clk) begin
    if (rst) lifeLoop<='0;
    else begin
        if (en1) lifeLoop[IN_fetchID]<=tc_on;
        if (tc_train) begin
            if (tc_previous!=bpFileRData.predTaken) assert (lifeLoop[bpUpdateActive.fetchID]);
            if (lifeLoop[bpUpdateActive.fetchID])
                $display("Y %x",lifeTick);
        end
    end
end
"""+mark))
