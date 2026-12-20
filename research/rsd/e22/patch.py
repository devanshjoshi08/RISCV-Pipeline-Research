"""Integrate table models and a checkpoint transition into one temporary simulator."""
from pathlib import Path
import shutil
here=Path(__file__).resolve().parent
def change(path,old,new,n=1):
    f=Path(path);s=f.read_text()
    assert s.count(old)==n,(path,old)
    f.write_text(s.replace(old,new))
for src in ('compact/tage.hpp','compact/loop.hpp','baselines/models.hpp','e22/direction.cpp'):
    shutil.copyfile(here.parent/src,Path(src).name)
s=Path('tage.hpp').read_text().replace('CompactTage','SmallerTage').replace('RSD_COMPACT_TAGE_HPP','RSD_SMALLER_TAGE_HPP')
assert 'array<U8,512> base' in s and ' & 511u;' in s
s=s.replace('array<U8,512> base','array<U8,256> base').replace(' & 511u;',' & 255u;').replace('512*2 +','256*2 +').replace('== 4096','== 3584')
Path('smaller.hpp').write_text(s)
change('Makefiles/Verilator.inc.mk','-CFLAGS "-Os"',f'-CFLAGS "-O2 -std=c++17" {Path.cwd()}/direction.cpp')
# The wider simulation signal only represents additional state in the 30-bit diagnostic.
change('FetchUnit/FetchUnitTypes.sv','typedef logic [BRANCH_GLOBAL_HISTORY_BIT_WIDTH-1 : 0] BranchGlobalHistoryPath;', 'typedef logic [29:0] BranchGlobalHistoryPath;')
f='FetchUnit/Gshare.sv'
change(f,'    int historyBits, reread;', '''    import "DPI-C" function int e22_read(input int m, input int pc, input int h);
    import "DPI-C" function void e22_update(input int m,input int pc,input int h,input int y);
    import "DPI-C" function void e22_report();
    int historyMode, tableMode;
    initial begin
        if (!$value$plusargs("ENCODE=%d",historyMode)) historyMode=0;
        if (!$value$plusargs("TABLE=%d",tableMode)) tableMode=0;
        $display("E22 %0d %0d",historyMode,tableMode);
    end
    final e22_report();
'''+(here/'advance.svh').read_text()+'''
    function automatic BranchGlobalHistoryPath advance(input BranchGlobalHistoryPath h,input logic y);
        if (historyMode==30) return {h[28:0],y};
        return {20'b0,next10(h[9:0],y,historyMode[3:0])};
    endfunction
    int historyBits, reread;''')
change(f,'(nextBrGlobalHistory << 1) | brPredTaken[i]','advance(nextBrGlobalHistory,brPredTaken[i])')
change(f,'(port.brResult[i].globalHistory << 1) | port.brResult[i].execTaken','advance(port.brResult[i].globalHistory,port.brResult[i].execTaken)')
change(f,'        if (hybridMode!=0) trainBoth(br);','''        if (tableMode!=0) begin
            assert(historyMode==30 || br.globalHistory[29:10]==0);
            e22_update(tableMode,br.brAddr,br.globalHistory,br.execTaken);
            if ($test$plusargs("VERBOSE22")) $display("T22 %0d %0d %0d",br.brAddr,br.globalHistory,br.execTaken);
        end else if (hybridMode!=0) trainBoth(br);''')
change(f,'                if (hybridMode!=0) begin','''                if (tableMode!=0) begin
                    assert(useTagged==1 && serviceMode==1 && jumpMode==2 && hybridMode==0);
                    assert(historyMode==30 || nextBrGlobalHistory[29:10]==0);
                    taggedDir[i]<=e22_read(tableMode,pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);
                    registeredProvider[i]<=0;
                end else if (hybridMode!=0) begin''')
