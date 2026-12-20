"""Use the actual dual-lookup table. Compare predictions before each training edge."""
from pathlib import Path
f=Path('FetchUnit/Gshare.sv')
s=f.read_text()
def edit(key,value):
    global s
    assert s.count(key)==1,key
    s=s.replace(key,value)
edit('    task automatic serve(input BranchResult br);','''    BranchResult actualWrite;
    logic validWrite;
    logic [1:0] rtlDirections;
    int comparisons24;
    always_comb begin
        validWrite=popPhtQueue || phtWE[0] || phtWE[1];
        if(popPhtQueue) actualWrite=deferred[headPtr];
        else if(phtWE[0])actualWrite=port.brResult[0];
        else actualWrite=port.brResult[1];
    end
    CompactDirection compact(
        .clk(port.clk), .rst(port.rst), .reset_index(resetIndex[8:0]),
        .fetch_pc(pcIn), .fetch_h(nextBrGlobalHistory),
        .directions(rtlDirections), .service(validWrite),
        .update_pc(actualWrite.brAddr), .update_h(actualWrite.globalHistory),
        .taken(actualWrite.execTaken));
    final $display("E24_COUNTS %0d",comparisons24);
    task automatic serve(input BranchResult br);''')
edit('            accepted=0;', '            comparisons24=0;\n            accepted=0;')
edit('                    taggedDir[i]<=e22_read(tableMode,pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);','''                    assert(tableMode==1);
                    if(e22_read(tableMode,pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory)!=int'(rtlDirections[i]))
                        $fatal(1,"E24 prediction mismatch on lane %0d PC %0x after %0d comparisons",i,pcIn,comparisons24);
                    comparisons24++;
                    taggedDir[i]<=rtlDirections[i];''')
edit('            e22_update(tableMode,br.brAddr,br.globalHistory,br.execTaken);','''            assert(validWrite && actualWrite==br);
            e22_update(tableMode,br.brAddr,br.globalHistory,br.execTaken);''')
f.write_text(s+'\n'+Path(__file__).with_name('Table.sv').read_text())
f=Path('Verification/TestMain.sv')
s=f.read_text()
edit('                        rCond++;','''                        rCond++;
                        $display("SITE %0d %0d %0d %0d",observed[sid].brAddr,observed[sid].globalHistory,
                            observed[sid].predTaken,observed[sid].execTaken);''')
f.write_text(s)
