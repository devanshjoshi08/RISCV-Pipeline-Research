"""Compile one probe against a fresh copy of the calendar-fixed CBP simulator."""
from pathlib import Path
import subprocess,sys,shutil
src,out=[Path(v).resolve() for v in sys.argv[1:]]
shutil.copytree(src,out)
shutil.copy(Path(__file__).with_name('probe.hpp'),out)
def sub(f,a,b):
    s=f.read_text()
    assert s.count(a)==1
    f.write_text(s.replace(a,b))
h=out/'cbp2016_tage_sc_l.h'
f=out/'cond_branch_predictor_interface.cc'
sub(h,'class folded_history','#include "probe.hpp"\nclass folded_history')
x='            update(PC, resolveDir, pred_taken, nextPC, pred_time_history);'
sub(h,x,'            tc_probe.before(GI);\n'+x+'\n            tc_probe.after(GI);')
sub(f,'            cbp2016_tage_sc_l.update(', '            tc_probe.cycle(execute_cycle);\n            cbp2016_tage_sc_l.update(')
sub(f,'    return my_prediction;', '''    assert(my_prediction==tage_sc_l_pred);
    tc_probe.observe(cbp2016_tage_sc_l,seq_no,piece,pc,pred_cycle,my_prediction);
    return my_prediction;''')
subprocess.run(['c++','-std=c++17','-O3',f,'lib/libcbp.a','-lz','-o','test'],cwd=out,check=True)
