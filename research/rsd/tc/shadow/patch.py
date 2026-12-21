"""Diagnostic only. The second predictor is a passive observer, never steering the pipeline."""
from pathlib import Path
def edit(f,a,b):
    p=Path(f);s=p.read_text()
    assert s.count(a)==1,a
    p.write_text(s.replace(a,b))
edit('FetchUnit/FetchUnitTypes.sv','[29:0] BranchGlobalHistoryPath','[61:0] BranchGlobalHistoryPath')
f='FetchUnit/Gshare.sv'
edit(f,'    import "DPI-C" function void e22_report();','''    import "DPI-C" function void e22_report();
    import "DPI-C" function int observe_read(input int pc,input int h);
    import "DPI-C" function void observe_write(input int pc,input int h,input int y);''')
edit(f,'    logic taggedDir[FETCH_WIDTH];','''    logic taggedDir[FETCH_WIDTH];
    logic mirrorDir[FETCH_WIDTH];''')
edit(f,'                taggedDir[i]<=0;','''                taggedDir[i]<=0;
                mirrorDir[i]<=0;''')
edit(f,'                    taggedDir[i]<=e22_read(tableMode,pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);','''                    assert(tableMode==1 && (historyMode==30 || historyMode==38));
                    taggedDir[i]<=e22_read(tableMode,pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory[29:0]);
                    mirrorDir[i]<=observe_read(pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory[59:30]);''')
edit(f,'            e22_update(tableMode,br.brAddr,br.globalHistory,br.execTaken);','''            e22_update(tableMode,br.brAddr,br.globalHistory[29:0],br.execTaken);
            observe_write(br.brAddr,br.globalHistory[59:30],br.execTaken);''')
edit(f,'            brGlobalHistory[i] = regBrGlobalHistory;', '''            brGlobalHistory[i] = {next.btbHit[i] && next.readIsCondBr[i],
                next.btbHit[i] && (!next.readIsCondBr[i] || mirrorDir[i]),regBrGlobalHistory[59:0]};''')
edit(f,'          30: return {h[28:0],y};','''          30: return {2'b00,phase_next(h[59:30],y,30,22,12,1),h[28:0],y};''')
edit(f,'          38: return phase_next(h,y,30,22,12,1);', '''          38: return {2'b00,h[58:30],y,phase_next(h[29:0],y,30,22,12,1)};''')
edit('direction.cpp','static CompactTage normal;','''static CompactTage normal;
static CompactTage observer;
extern "C" int observe_read(int pc,int h){return observer.predict(pc,h);}
extern "C" void observe_write(int pc,int h,int y){observer.train(pc,h,y);}''')
edit('Verification/TestMain.sv','                        rCond++;','''                        rCond++;
                        $display("PAIR %0d %0d %0d %0d %0d %0d %0d",observed[sid].brAddr,
                            observed[sid].globalHistory[29:0],observed[sid].globalHistory[59:30],
                            observed[sid].globalHistory[61],observed[sid].predTaken,
                            observed[sid].globalHistory[60],observed[sid].execTaken);''')
