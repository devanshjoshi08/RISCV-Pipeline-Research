"""Surgical direction override for two previously identified dynamic instances."""
from pathlib import Path
p=Path('FetchUnit/Gshare.sv')
s=p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)
edit('    logic brPredTaken[FETCH_WIDTH];','''    logic brPredTaken[FETCH_WIDTH];
    int correctOne;
    wire [31:0] tick=TestMain.main.main.core.memoryDependencyPredictor.mdCycle+1;
    wire [31:0] targetTick=historyBits==6 ? 1353596 : 2191208;
    wire [31:0] targetSID=historyBits==6 ? 236 : 156;
    wire inWindow=tick>=targetTick-100 && tick<=targetTick;
    logic pickedOne[FETCH_WIDTH];
    initial begin
        if (!$value$plusargs("CORRECT=%d",correctOne)) correctOne=0;
        $display("CORRECT %0d",correctOne);
    end
    always @(posedge port.clk) begin
        if (!port.rst && tick>=targetTick-100 && tick<targetTick+100) begin
            for(int i=0;i<FETCH_WIDTH;i++) begin
                if (next.updateBrHistory[i])
                    $display("FETCH %0d %0d %x %0d %0d %0d %0d %0d",tick,i,
                        TestMain.main.main.core.ifStage.pipeReg[i].pc,
                        TestMain.main.main.core.ifStage.pipeReg[i].sid,
                        regBrGlobalHistory,next.btbHit[i],phtRV[i],brPredTaken[i]);
                if (pickedOne[i]) $display("OVERRIDE %0d %0d %0d",tick,i,brPredTaken[i]);
            end
            for(int i=0;i<INT_ISSUE_WIDTH;i++)
                if (TestMain.main.main.core.intRwStage.brResult[i].valid)
                    $display("RESOLVE %0d %x %0d %0d %0d",tick,
                        TestMain.main.main.core.intRwStage.brResult[i].brAddr,
                        TestMain.main.main.core.intRwStage.pipeReg[i].opId.sid,
                        TestMain.main.main.core.intRwStage.brResult[i].predTaken,
                        TestMain.main.main.core.intRwStage.brResult[i].execTaken);
        end
    end''')
edit('            brPredTaken[i] = FALSE;', '''            brPredTaken[i] = FALSE;
            pickedOne[i] = FALSE;''')
edit('            // Assert BTB is hit,', '''            if (inWindow && next.updateBrHistory[i] && brPredTaken[i] &&
                next.readIsCondBr[i] && TestMain.main.main.core.ifStage.pipeReg[i].pc=='h1718 &&
                TestMain.main.main.core.ifStage.pipeReg[i].sid==targetSID) begin
                pickedOne[i]=TRUE;
                if (correctOne==1) brPredTaken[i]=FALSE;
            end
            // Assert BTB is hit,''')
p.write_text(s)
