"""Extend the E12 model only in the current scratch checkout."""
from pathlib import Path
p=Path('FetchUnit/Gshare.sv')
s=p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
edit('    task automatic serve(',Path(__file__).with_name('hybrid.svh').read_text()+'    task automatic serve(')
edit('        if (useTagged!=0) trainTagged(br);','''        if (hybridMode!=0) trainBoth(br);
        else if (useTagged!=0) trainTagged(br);''')
edit("            baseTable[resetIndex[8:0]]=2'b10;", """            baseTable[resetIndex[8:0]]=2'b10;
            localDir[resetIndex[8:0]]=2'b10;
            globalDir[resetIndex[9:0]]=2'b10;
            chooseGlobal[resetIndex[8:0]]=2'b01;
            updated=0; disagree=0; favoredGlobal=0;""")
edit('                if (useTagged!=0) begin','''                if (hybridMode!=0) begin
                    assert(useTagged==1 && serviceMode==1);
                    taggedDir[i]<=chosenDir(pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);
                    registeredProvider[i]<=bothDirs(pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);
                end else if (useTagged!=0) begin''')
p.write_text(s)
