"""Add the recognition logic to the existing registered training stage."""
from pathlib import Path

here = Path(__file__).resolve().parent
src = Path('Scheduler/MemoryDependencyPredictor.sv')
s = src.read_text()

def replace(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old,new)

replace('    // Pipeline training', '''    int confirmMD;
    logic recentMatch, acceptRequest;
    logic [15:0] phase;
    initial begin
        if (!$value$plusargs("CONFIRM=%d",confirmMD)) confirmMD=0;
        assert (confirmMD inside {0,1});
        $display("CONFIRM %0d",confirmMD);
    end
    RecentConflict recent(
        .clk(port.clk), .rst(port.rst), .rotate(sweep==1), .confirm(confirmMD==1),
        .request(learnValid[0]), .index(learnIndex[0]),
        .match(recentMatch), .allow(acceptRequest), .phase(phase)
    );

    // Full uncapped traces, including skipped requests, for external replay.
    always_ff @(posedge port.clk) begin
        if (!port.rst) begin
            assert (!(confirmMD==1 && sweep==1));
            assert (sweep==0 || phase==mdCycle[15:0]);
            if (learnValid[0])
                $display("RECENT %0d %0d %0d %0d %0d",mdCycle+1,TestMain.numCommittedRISCV_Op,
                    learnIndex[0],sweep==0 && recentMatch,mdtWE[0] && !erase);
        end
    end
    final $display("REQUESTS %0d",mdSeen);

    // Pipeline training''')
replace('mdtWE[i] = learnValid[i] && fixedMD==0', 'mdtWE[i] = acceptRequest && fixedMD==0')
replace('mdCycle[5:0]==63','phase[5:0]==63')
replace("MDT_IndexPath'(focus) : mdCycle[15:6]", "MDT_IndexPath'(focus) : phase[15:6]")
src.write_text(s+'\n'+(here/'recent.sv').read_text())
