"""Add passive retirement and service probes in the pinned RSD scratch tree."""
from pathlib import Path
def patch(path,key,new):
    p=Path(path)
    s=p.read_text()
    assert s.count(key)==1,key
    p.write_text(s.replace(key,new))
patch('Verification/TestMain.sv','                        rCond++;','''                        rCond++;
                        if ($test$plusargs("OBSERVE")) $display("B18 %0t %0d %0d %0d %0d %0d %0d %0d",$time,sid,
                            observed[sid].brAddr,observed[sid].globalHistory,observed[sid].savedProvider,
                            observed[sid].predTaken,observed[sid].execTaken,observed[sid].mispred);''')
patch('FetchUnit/Gshare.sv','        updated++;','''        if ($test$plusargs("OBSERVE")) $display("T18 %0t %0d %0d %0d %0d %0d %0d %0d",$time,br.brAddr,br.globalHistory,
            br.savedProvider,br.execTaken,localDir[l],globalDir[g],chooseGlobal[l]);
        updated++;''')
