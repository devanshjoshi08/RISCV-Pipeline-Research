"""Test adjacent prior ideas, lane suppression and earlier count repair in E25."""
from pathlib import Path
def change(path,old,new):
    f=Path(path);s=f.read_text()
    assert s.count(old)==1,(path,old)
    f.write_text(s.replace(old,new))
change('FetchUnit/FetchUnitTypes.sv','    PC_Path brAddr;', '    logic backward;\n    PC_Path brAddr;')
change('Pipeline/IntegerBackEnd/IntegerExecutionStage.sv','brResult[i].isCondBr = !isJump[i];',
       '''brResult[i].isCondBr = !isJump[i];
            brResult[i].backward = $signed(ExtendBranchDisplacement(brSubInfo[i].brDisp)) < 0;''')
f='FetchUnit/Gshare.sv'
change(f,'    int historyMode, tableMode;', '''    int historyMode, tableMode;
    int suppressed=0;
    final $display("SUPPRESSED %0d",suppressed);''')
change(f,'    function automatic BranchGlobalHistoryPath advance(input BranchGlobalHistoryPath h,input logic y);',
       '''    function automatic BranchGlobalHistoryPath advance(input BranchGlobalHistoryPath h,input logic y,input logic backward);
        logic [7:0] run;
        run=h[29:22];''')
change(f,'          30: return {h[28:0],y};','''          30: return {h[28:0],y};
          35,36: begin
            if (historyMode==35 || backward) begin
                if (historyMode==35 ? (h[0]!=y) : !y) run=0;
                else if (run!=255) run=run+1;
            end
            return {run,h[20:0],y};
          end
          37: begin
            if (y!=h[0]) return {h[22:9],(h[8]?7'h7f:h[7:1]),8'b0,y};
            if (h[8:1]==255) return h;
            return {h[29:9],(h[8:1]+8'd1),y};
          end''')
change(f,'advance(nextBrGlobalHistory,brPredTaken[i])','advance(nextBrGlobalHistory,brPredTaken[i],next.btbOut[i]<next.fetchStagePC[i])')
change(f,'advance(port.brResult[i].globalHistory,port.brResult[i].execTaken)',
       'advance(port.brResult[i].globalHistory,port.brResult[i].execTaken,port.brResult[i].backward)')
guard='next.updateBrHistory[0] && brPredTaken[0] && !next.readIsCondBr[0]'
change(f,'                next.updateBrHistory[i];','                next.updateBrHistory[i] && !(i==1 && '+guard+');')
rewind='''            if (tableMode==4 || tableMode==5) begin
                logic rewindCounts;
                rewindCounts = clear;
                for (int i=0;i<INT_ISSUE_WIDTH;i++)
                    rewindCounts |= port.brResult[i].valid && port.brResult[i].mispred;
                if (rewindCounts) e25_flush();
            end'''
change(f,rewind,'')
change(f,'''            if (tableMode==4 || tableMode==5) begin
                if (!clear) for''','''            if ('''+guard+''' && next.btbHit[1] && next.readIsCondBr[1] && next.updateBrHistory[1])
                suppressed++;
'''+rewind.replace('            end','').rstrip()+'''
                else for''')
