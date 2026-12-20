"""Apply simulation controls to pinned RSD with both legacy probe patches."""
from pathlib import Path
import os
def change(path, edits):
    p=Path(path)
    src=p.read_text()
    for a,b in edits:
        if src.count(a)!=1: raise ValueError(a)
        src=src.replace(a,b)
    p.write_text(src)
change('Scheduler/MemoryDependencyPredictor.sv', [
('    int mdCycle, mdSeen;',"""    int mdCycle, mdSeen;
    // FORCEAT -1 native, 0 never train target, positive retired threshold.
    int forceAt, focus, sweep, eraseCount;
    logic forced, inject, erase;
    initial begin
        if (!$value$plusargs("FORCEAT=%d",forceAt)) forceAt=-1;
        if (!$value$plusargs("FOCUS=%d",focus)) focus=455;
        if (!$value$plusargs("SWEEP=%d",sweep)) sweep=0;
        assert (STORE_ISSUE_WIDTH==1 && MDT_ENTRY_NUM==1024);
        assert (sweep==0 || (sweep==1 && forceAt==-1));
        $display("SETTING %0d %0d %0d",forceAt,focus,sweep);
    end"""),
('    logic prediction[RENAME_WIDTH];',"""    logic prediction[RENAME_WIDTH];
    always_ff @(posedge port.clk) begin
        if (port.rst) begin
            forced<=0;
            eraseCount<=0;
        end else begin
            if (inject) forced<=1;
            if (erase) eraseCount<=eraseCount+1;
            if (learnValid[0] && mdSeen<40)
                $display("REQUEST %0d %0d %0d",mdCycle+1,TestMain.numCommittedRISCV_Op,learnIndex[0]);
            if (mdtWE[0] && !erase && (mdSeen<40 || inject))
                $display("APPLIED %0d %0d %0d %0d",mdCycle+1,TestMain.numCommittedRISCV_Op,mdtWA[0],inject);
        end
    end
    final $display("ERASED %0d",eraseCount);"""),
('mdtWE[i] = learnValid[i] && fixedMD==0;',"""mdtWE[i] = learnValid[i] && fixedMD==0 &&
                (forceAt<0 || int'(learnIndex[i])!=focus);"""),
('        // In reset sequence,',"""        // Preserve real writes to other entries. A competing write defers
        // injection, or skips a scheduled clear. Record actual injection time.
        inject=!port.rst && !forced && forceAt>0 && !mdtWE[0] &&
            TestMain.numCommittedRISCV_Op >= forceAt;
        erase=!port.rst && sweep==1 && !mdtWE[0] && mdCycle[5:0]==63;
        if (inject || erase) begin
            mdtWE[0]=TRUE;
            mdtWA[0]=inject ? MDT_IndexPath'(focus) : mdCycle[15:6];
            mdtWV[0].counter=inject;
        end

        // In reset sequence,""")])
change('FetchUnit/Gshare.sv',[
('    PHT_IndexPath resetIndex;', '    PHT_IndexPath resetIndex;\n'+Path(__file__).with_name(os.environ.get("TAG_SOURCE","tagged.svh")).read_text()),
('phtRV[i][PHT_ENTRY_WIDTH - 1] && next.btbHit[i];',
 '(useTagged!=0 ? taggedDir[i] : phtRV[i][PHT_ENTRY_WIDTH - 1]) && next.btbHit[i];')])
if os.environ.get('EVENTS')=='1':
    change('Verification/TestMain.sv', [('endmodule',Path(__file__).with_name('events.svh').read_text()+'\nendmodule')])
