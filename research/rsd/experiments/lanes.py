"""Diagnostic for the two-lane RSD configuration. Leave the direction outputs intact."""
from pathlib import Path
p = Path('FetchUnit/Gshare.sv')
s = p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)

edit('    int jumpMode;', '''    int laneMode, pairs, exposed, changed;
    logic pairSeen, overridingRepair;
    initial begin
        if (!$value$plusargs("LANE=%d",laneMode)) laneMode=0;
        assert(FETCH_WIDTH==2);
    end
    always_ff @(posedge port.clk) begin
        if (port.rst) begin
            pairs<=0;
            exposed<=0;
            changed<=0;
        end else if (pairSeen) begin
            pairs<=pairs+1;
            if (!overridingRepair) begin
                exposed<=exposed+1;
                if (((regBrGlobalHistory<<1) | brPredTaken[1]) != regBrGlobalHistory)
                    changed<=changed+1;
                if (laneMode!=0) assert(nextBrGlobalHistory==regBrGlobalHistory);
            end
        end
    end
    final $display("LANE %0d %0d %0d %0d",laneMode,pairs,exposed,changed);
    int jumpMode;''')
edit('        nextBrGlobalHistory = regBrGlobalHistory;', '''        nextBrGlobalHistory = regBrGlobalHistory;
        pairSeen=FALSE;
        overridingRepair=FALSE;''')
edit('            // Generate next brGlobalHistory.', '''            if (i==1 && updateHistory[i] && next.updateBrHistory[0] &&
                brPredTaken[0] && !next.readIsCondBr[0]) begin
                pairSeen=TRUE;
                if (laneMode!=0) updateHistory[i]=FALSE;
            end
            // Generate next brGlobalHistory.''')
edit('            if (mispred) begin', '''            if (mispred) begin
                overridingRepair=TRUE;''')
p.write_text(s)
