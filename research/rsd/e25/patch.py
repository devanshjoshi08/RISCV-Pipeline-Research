"""Specialize E23 models 4,5 as speculative-loop variants, 4096 and 4216 bits."""
from pathlib import Path
from shutil import copyfile
art=Path(__file__).resolve().parent
def change(path,old,new):
    f=Path(path);s=f.read_text()
    assert s.count(old)==1,(path,old)
    f.write_text(s.replace(old,new))
copyfile(art/'spec.hpp','spec.hpp')
Path('reduced.hpp').write_text(Path('smaller.hpp').read_text().replace('SmallerTage','ReducedTage').replace('SMALLER','REDUCED').replace('<U8,256>','<U8,196>').replace('256*2','196*2').replace('== 3584','== 3464'))
change('reduced.hpp','& 255u;','& 255u;\n        if (q.bimodal >= 196) q.bimodal -= 128;')
change('Pipeline/FetchStage/FetchStageIF.sv','modport BranchPredictor(\n    input,\n'.replace('input,','input'),'modport BranchPredictor(\n    input\n        fetchStagePC,\n')
f='FetchUnit/Gshare.sv'
change(f,'    import "DPI-C" function void e22_report();','''    import "DPI-C" function void e22_report();
    import "DPI-C" function void e25_advance(input int pc, input int y);
    import "DPI-C" function void e25_flush();''')
change(f,'''        end else begin
            for (int i=0;i<FETCH_WIDTH;i++) begin
                if (tableMode!=0) begin''','''        end else begin
            if (tableMode==4 || tableMode==5) begin
                if (!clear) for (int i=0;i<FETCH_WIDTH;i++)
                    if (updateHistory[i]) e25_advance(next.fetchStagePC[i],brPredTaken[i]);
            end
            for (int i=0;i<FETCH_WIDTH;i++) begin
                if (tableMode!=0) begin''')
change(f,'''        end
    end
    final $display("SERVICE_STATS''','''            if (tableMode==4 || tableMode==5) begin
                logic rewindCounts;
                rewindCounts = clear;
                for (int i=0;i<INT_ISSUE_WIDTH;i++)
                    rewindCounts |= port.brResult[i].valid && port.brResult[i].mispred;
                if (rewindCounts) e25_flush();
            end
        end
    end
    final $display("SERVICE_STATS''')
f='direction.cpp'
change(f,'static LoopControl adjunct;', '''#include "reduced.hpp"
#include "spec.hpp"
static ReducedTage reduced;
static LoopControlTest adjunct;
extern "C" void e25_advance(int pc,int y){adjunct.query(pc,true,y);}
extern "C" void e25_flush(){adjunct.restore();}''')
change(f,'adjunct.predict(p)','adjunct.query(p)')
change(f,'m==4 ? trimmed.predict(p,h) : normal.predict(p,h)','m==4 ? reduced.predict(p,h) : trimmed.predict(p,h)')
change(f,'m==1||m==5','m==1')
change(f,'if(m==4||m==6)','if(m==4)reduced.train(p,h,y);\n    if(m==5||m==6)')
change(f,'reads,calls);}',r'''reads,calls);
std::printf("SPEC_LOOP %u %u %u %u %u\n",adjunct.hits,adjunct.different,adjunct.redirected,adjunct.steps,adjunct.resets);}''')
