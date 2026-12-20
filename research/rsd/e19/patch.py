"""Passive metadata. A dynamic key is the clock edge of the table read and its lane."""
from pathlib import Path
def patch(name,src,dst,n=1):
    f=Path(name)
    s=f.read_text()
    assert s.count(src)==n,(f,src)
    f.write_text(s.replace(src,dst))
patch('FetchUnit/FetchUnitTypes.sv','    logic [1:0] savedProvider;', '''    logic [1:0] savedProvider;
    logic [31:0] obsKey;
    logic [2:0] obsMeta;''',2)
f='Pipeline/FetchStage/FetchStageIF.sv'
patch(f,'    logic [1:0] savedProvider[FETCH_WIDTH];','''    logic [1:0] savedProvider[FETCH_WIDTH];
    logic [31:0] obsKey[FETCH_WIDTH];
    logic obsChoose[FETCH_WIDTH];''')
patch(f,'        savedProvider,','''        savedProvider,
        obsKey,
        obsChoose,''',2)
patch('Pipeline/FetchStage/FetchStage.sv','            brPred[i].savedProvider = port.savedProvider[i];','''            brPred[i].savedProvider = port.savedProvider[i];
            brPred[i].obsKey = port.obsKey[i];
            brPred[i].obsMeta = {port.btbHit[i],port.readIsCondBr[i],port.obsChoose[i]};''')
patch('Pipeline/IntegerBackEnd/IntegerExecutionStage.sv','            brResult[i].savedProvider = bPred[i].savedProvider;','''            brResult[i].savedProvider = bPred[i].savedProvider;
            brResult[i].obsKey = bPred[i].obsKey;
            brResult[i].obsMeta = bPred[i].obsMeta;''')
patch('Verification/TestMain.sv','                        rCond++;','''                        rCond++;
                        $display("B19 %0d %0d %0d %0d %0d %0d %0d %0d",observed[sid].obsKey,observed[sid].obsMeta,
                            observed[sid].brAddr,observed[sid].globalHistory,observed[sid].savedProvider,
                            observed[sid].predTaken,observed[sid].execTaken,observed[sid].mispred);''')
f='FetchUnit/Gshare.sv'
patch(f,'    int hybridMode,','    int unsigned obsCycle;\n    int hybridMode,')
patch(f,'        updated++;','''        $display("T19 %0d %0d %0d %0d %0d %0d %0d %0d %0d",obsCycle,br.obsKey,br.brAddr,br.globalHistory,
            br.savedProvider,br.execTaken,localDir[l],globalDir[g],chooseGlobal[l]);
        updated++;''')
patch(f,'            updated=0;', '''            obsCycle<=0;
            for (int i=0;i<FETCH_WIDTH;i++) begin
                next.obsKey[i]<=0;
                next.obsChoose[i]<=0;
            end
            updated=0;''')
patch(f,'                if (hybridMode!=0) begin','''                next.obsKey[i]<=2*obsCycle+i;
                next.obsChoose[i]<=chooseGlobal[(pcIn[10:2]+i)&511][1];
                if (hybridMode!=0) begin''')
patch(f,'                    assert(useTagged==1 && serviceMode==1);','''                    obsCycle<=obsCycle+1;
                    assert(useTagged==1 && serviceMode==1);''')
patch('Pipeline/FetchStage/FetchStageIF.sv','        icReadDataOut,\n        btbOut,','        icReadDataOut,\n        btbHit,\n        readIsCondBr,\n        btbOut,')
