from pathlib import Path
import os,subprocess,sys
F=Path(__file__).resolve().parent
root=F.parent
sys.path.insert(0,str(root/'correction'))
from build import d,work,od,names,sha
from monitor import out as monitor,once
out=root/'scratch/frozen'
def build():
    out.mkdir(exist_ok=True,parents=True)
    body=(monitor/'ooo_cpu.cc').read_text()
    x='  if (!arch_instr.branch_prediction) {'
    s='#include "override.hh"\n'+once(body,x,'''  if (arch_instr.branch==BRANCH_CONDITIONAL) {
    arch_instr.branch_prediction=control::instance().next(arch_instr.instr_id,arch_instr.ip.to<uint64_t>(),arch_instr.branch_taken,always_taken,arch_instr.branch_prediction);
  }
'''+x)
    p=out/'ooo_cpu.cc'
    p.write_text(s)
    pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++')
    subprocess.run([cxx,'-O3','-std=c++17','-I'+str(F),'-I'+str(monitor),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-c',p,'-o',out/'cpu.o'],cwd=d,check=True)
    objs=sorted(od.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(od/'src_ooo_cpu.cc.o')]=out/'cpu.o'
    objs[objs.index(od/'src_generated_environment.cc.o')]=monitor/'generated_environment.o'
    for name in names:
        subprocess.run([cxx,*objs,od/(name+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',out/name],cwd=d,check=True)
        print(name,sha(out/name))
if __name__=='__main__':build()
