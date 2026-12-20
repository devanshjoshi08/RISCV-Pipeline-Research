"""Expose two standard jump controls for the E10 ablation."""
from pathlib import Path
p = Path('FetchUnit/Gshare.sv')
s = p.read_text()
def edit(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)

edit('    int useTagged,', '''    int jumpMode;
    initial begin
        if (!$value$plusargs("JUMP=%d",jumpMode)) jumpMode=0;
        $display("JUMP %0d",jumpMode);
    end
    int useTagged,''')
edit('(useTagged!=0 ? taggedDir[i] : phtRV[i][PHT_ENTRY_WIDTH - 1]) && next.btbHit[i];',
     '''next.btbHit[i] && ((jumpMode!=0 && !next.readIsCondBr[i]) ||
                    (useTagged!=0 ? taggedDir[i] : phtRV[i][PHT_ENTRY_WIDTH - 1]));''')
for lhs in ('pushPhtQueue', 'phtWE[i]'):
    edit(lhs+' = port.brResult[i].valid;', lhs+' = port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr);')
edit('if (port.brResult[i].valid)\n                    trainTagged', '''if (port.brResult[i].valid && (jumpMode!=2 || port.brResult[i].isCondBr))
                    trainTagged''')
p.write_text(s)
