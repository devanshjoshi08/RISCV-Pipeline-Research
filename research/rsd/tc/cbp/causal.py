"""Sensitivity after discovering that the reference IMLI cannot reset on a fall-through."""
import sys,subprocess,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
src,dst,out,a,b=[Path(p).resolve() for p in sys.argv[1:]]
assert __debug__
shutil.copytree(src,dst)
p=dst/'cbp2016_tage_sc_l.h'
s=p.read_text()
def edit(x,y):
    global s
    assert s.count(x)==1,x
    s=s.replace(x,y)
edit('#include "word.hpp"', '''#include "word.hpp"
#include <unordered_set>
static std::unordered_set<uint64_t> tc_back;
static uint64_t tc_resets=0,tc_saturated=0;''')
edit('                if (nextPC < PC)\n\n                {\n                    //This branch corresponds to a loop',
     '''                if (taken) {
                    if(nextPC<PC) tc_back.insert(PC);
                    else tc_back.erase(PC);
                }
                tc_saturated += (active_hist.IMLIcount==255);
                if ((taken && nextPC<PC) || (!taken && tc_back.count(PC)))
                {
                    tc_resets+=!taken;
                    // No knowledge of a non-taken branch's target before first seen taken.''')
edit('            std::cerr<<"TC "', r'''            std::cerr<<"CAUSAL "<<tc_resets<<" "<<tc_saturated<<" "<<tc_back.size()<<"\n";
            std::cerr<<"TC "''')
p.write_text(s)
subprocess.run(['c++','-std=c++17','-O3','cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o','measure'],cwd=dst,check=True)
sys.argv=[__file__,str(dst),str(out),str(a),str(b)]
code=(here/'run.py').read_text().replace('(-1,0,1,2,3)','(0,1,2)').replace('==60','==36')
exec(compile(code,'run.py','exec'))
