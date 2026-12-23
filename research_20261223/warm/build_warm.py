from pathlib import Path
import os,sys,subprocess
F=Path(__file__).resolve().parent
root=F.parent
sys.path.insert(0,str(root/'correction'))
from build import d,od,names,sha
from monitor import out as monitor,once
out=root/'scratch/warm'
def build():
    out.mkdir(exist_ok=True,parents=True)
    body=(monitor/'ooo_cpu.cc').read_text()
    x='  if (!arch_instr.branch_prediction) {'
    s='#include "steer.hh"\n'+once(body,x,'''  const bool predicted_matches = predicted_branch_target==arch_instr.branch_target;
  arch_instr.branch_prediction=steer::state().record(arch_instr.instr_id,arch_instr.ip.to<uint64_t>(),
      arch_instr.branch==BRANCH_CONDITIONAL,arch_instr.branch_taken,always_taken,arch_instr.branch_prediction,warmup,
      static_cast<unsigned>(current_time.time_since_epoch()/clock_period));
'''+x)
    s=once(s,'  return stop_fetch;', '''  return steer::state().group(arch_instr.instr_id,warmup,arch_instr.branch==BRANCH_CONDITIONAL,arch_instr.branch_taken,
      arch_instr.branch_prediction,predicted_matches,stop_fetch);''')
    p=out/'ooo_cpu.cc';p.write_text(s)
    pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++')
    subprocess.run([cxx,'-O3','-std=c++17','-I'+str(F),'-I'+str(monitor),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-c',p,'-o',out/'cpu.o'],cwd=d,check=True)
    objs=sorted(od.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(od/'src_ooo_cpu.cc.o')]=out/'cpu.o'
    objs[objs.index(od/'src_generated_environment.cc.o')]=monitor/'generated_environment.o'
    for cfg in names:
        subprocess.run([cxx,*objs,od/(cfg+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',out/cfg],cwd=d,check=True)
        print(cfg,sha(out/cfg))
if __name__=='__main__':build()
