"""Apply to the private E27 simulator. Preserve legacy output and add new modes."""
from pathlib import Path
import shutil
art=Path(__file__).resolve().parent
def change(f,old,new,n=1):
    p=Path(f);s=p.read_text()
    assert s.count(old)==n,(p,old,s.count(old))
    p.write_text(s.replace(old,new))
f='FetchUnit/Gshare.sv'
change(f,'    function automatic BranchGlobalHistoryPath advance(',
        (art/'union.svh').read_text()+'\n    function automatic BranchGlobalHistoryPath advance(')
change(f,'          30: return {h[28:0],y};','''          30: return {h[28:0],y};
          38: return phase_next(h,y,30,22,12,1);
          39: return phase_next(h,y,30,22,12,3);
          40: return tc_next(h,y,56);
          41: return tc_next(h,y,8064);''')
change(f,'if (tableMode==4 || tableMode==5) begin','if (tableMode==4 || tableMode==5 || tableMode==8) begin')
change(f,'e25_advance(input int pc, input int y);','e25_advance(input int pc, input int y, input int m);')
change(f,'function void e25_flush();','function void e25_flush(input int m);')
change(f,'if (rewindCounts) e25_flush();','if (rewindCounts) e25_flush(tableMode);')
change(f,'e25_advance(next.fetchStagePC[i],brPredTaken[i]);','e25_advance(next.fetchStagePC[i],brPredTaken[i],tableMode);')
shutil.copyfile(art/'loop.hpp','loop8.hpp')
s=Path('tage.hpp').read_text().replace('CompactTage','HystTage').replace('RSD_COMPACT_TAGE_HPP','RSD_SHARED_TAGE_HPP')
s=s.replace('base.fill(2);','sign.fill(1);')
s=s.replace('update(base[q.bimodal], taken, 3);','writeBias(q.bimodal,taken);')
s=s.replace('base[q.bimodal]','bias(q.bimodal)')
s=s.replace('std::array<U8,512> base;', '''std::array<U8,512> sign;
    std::array<U8,64> hyst{};
    U8 bias(unsigned i)const{return 2*sign[i]+hyst[i>>3];}
    void writeBias(unsigned i,bool taken){
        U8 v=bias(i);update(v,taken,3);
        sign[i]=v>>1;hyst[i>>3]=v&1;
    }''')
s=s.replace('512*2 +','512+64+448 +')
assert 'base[' not in s and '512+64+448' in s
Path('hyst.hpp').write_text(s)
f='direction.cpp'
change(f,'static LoopControlTest adjunct;', '''static LoopControlTest adjunct;
#include "hyst.hpp"
#include "loop8.hpp"
static HystTage sharedTable;
static LocalLoop local;''')
change(f,'e25_advance(int pc,int y){adjunct.query(pc,true,y);}','e25_advance(int pc,int y,int m){if(m==8)local.advance(pc,y);else adjunct.query(pc,true,y);}')
change(f,'e25_flush(){adjunct.restore();}','e25_flush(int m){if(m==8)local.restore();else adjunct.restore();}')
change(f,'    ++reads;', '''    ++reads;
    if(m==8)return local.predict(p,sharedTable.predict(p,h));''')
change(f,'    ++calls;', '''    ++calls;
    if(m==8){local.train(p,y,sharedTable.predict(p,h));sharedTable.train(p,h,y);}''')
change(f,'extern "C" void e22_report(){',r'''extern "C" void e22_report(){
    std::printf("LOCAL %llu %llu %llu %llu %llu %llu %llu\n",local.reads,local.eligible,
          local.overrides,local.disagree,local.advances,local.flushes,local.allocations);
    ''')
