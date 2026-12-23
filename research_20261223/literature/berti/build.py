"""Use the existing corrected scheduler build and alter only Berti in scratch."""
import hashlib, os, subprocess
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
c=root/'scratch/champ'
d=c/'dpc4'
b=c/'build'
o=here/'scratch'
files=d/'prefetcher/berti'
pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
name='1C.fullBW.baseline'
def sha(x):
    return hashlib.sha256(x.read_bytes()).hexdigest()
def run(cmd):
    subprocess.run(cmd,check=True,cwd=d)
def build():
    o.mkdir(exist_ok=True)
    assert sha(files/'berti.cc')=='d1b818b37afd282245f9633e1f19b81d81bd689a2f990340153846dd2a7a4569'
    assert sha(files/'berti_aux.cc')=='bb126918aeaf35a8c491c0229d15e603c1b6af7bd73e67679063b16eb6f2710d'
    assert sha(files/'berti_params.h')=='4c9a70f68d087df02799e782f64ff3bd477b40d6fb9a013dde6604439718aa10'
    assert sha(c/'guard/ooo_cpu.cc')=='4f0cf7a931391ce0a626c448158dcb8b2b8c9f34af9a08e387474b1b817bcc55'
    cxx=os.getenv('CXX','c++')
    opts=[cxx,'-O3','-std=c++17','-fno-access-control','-DCHAMPSIM_MODULE','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-I'+str(files),'-I'+str(here)]
    link=['-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt']
    aux=b/'prefetcher_berti_berti_aux.cc.o'
    run([*opts,here/'micro.cc',aux,*link,'-o',o/'micro'])
    objs=sorted(b.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(b/'src_ooo_cpu.cc.o')]=c/'guard/ooo_cpu.o'
    src=(files/'berti.cc').read_text().replace('#include "cache.h"','#include "cache.h"\n#include "phase.hh"')
    clock='auto current_core_cycle = intern_->current_time.time_since_epoch() / intern_->clock_period'
    assert src.count(clock)==2
    src=src.replace(clock,clock+' + trial.origin')
    for ptr,expr in [('index','pref_latency'),('pointer_prev','(pref_latency + demand_latency)')]:
        query='l1d_get_berti_prev_requests_table('+ptr+', offset, current_core_cycle - '+expr+', b);'
        assert src.count(query)==1
        src=src.replace(query,query+'\n          trial.inspect(*this,intern_->warmup,current_core_cycle,'+ptr+',offset,current_core_cycle - '+expr+',b);')
    add='l1d_add_prev_requests_table(index, offset, current_core_cycle);'
    assert src.count(add)==1
    src=src.replace(add,add+'\n    if(!l1d_prev_requests_table_head) trial.primed=true;')
    (o/'berti.cc').write_text(src)
    run([*opts,'-c',o/'berti.cc','-o',o/'berti.o'])
    objs[objs.index(b/'prefetcher_berti_berti.cc.o')]=o/'berti.o'
    run([cxx,*objs,b/(name+'.o'),*link,'-o',o/'native'])
    src=(files/'berti_aux.cc').read_text()
    assert src.count('= cycle & L1D_TIME_MASK;')==3
    src=src.replace('= cycle & L1D_TIME_MASK;','= cycle;')
    src=src.replace('<= (cycle & L1D_TIME_MASK) + extra_time','<= cycle')
    (o/'wide.cc').write_text(src)
    run([*opts,'-c',o/'wide.cc','-o',o/'wide.o'])
    objs[objs.index(aux)]=o/'wide.o'
    run([cxx,*objs,b/(name+'.o'),*link,'-o',o/'wide'])
if __name__=='__main__':build()
