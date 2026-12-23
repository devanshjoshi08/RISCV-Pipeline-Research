"""Link an isolated conditional direction and eligibility model to monitored DPC4."""
import sys,os,subprocess,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
root=D.parent
W=root/'scratch/eligible'
sys.path.insert(0,str(root/'timed'))
from compose import champ,replace_once
def build():
    W.mkdir(exist_ok=True,parents=True)
    raw=root/'scratch/visibility/ext/ref.h'
    assert raw.exists(),'run visibility/build.py and visibility/extra.py first'
    s=raw.read_text()
    s=replace_once(s,'            bool pred_taken = tage_pred;', '''            bool pred_taken = tage_pred;
            if (vis::tag_only) return tage_pred;''')
    (W/'ref.h').write_text(s)
    src=(champ.work/'monitor/ooo_cpu.cc').read_text()
    src=replace_once(src,'#include "ooo_cpu.h"','''#include "ooo_cpu.h"
extern "C" bool eligible_predict(uint64_t,uint64_t,int,bool,uint64_t,uint64_t,bool,bool,unsigned,bool);
extern "C" void eligible_ready(uint64_t,unsigned);
extern "C" void eligible_tick(unsigned);
static_assert(BRANCH_DIRECT_JUMP==0 && BRANCH_CONDITIONAL==2 && BRANCH_RETURN==5 && NOT_BRANCH==7);
''')
    tick='static_cast<unsigned>(current_time.time_since_epoch()/clock_period)'
    x='  if (!arch_instr.branch_prediction) {'
    src=replace_once(src,x,'''  arch_instr.branch_prediction = eligible_predict(arch_instr.instr_id, arch_instr.ip.to<uint64_t>(), arch_instr.branch,
        arch_instr.branch_taken, arch_instr.branch_target.to<uint64_t>(), predicted_branch_target.to<uint64_t>(), always_taken,
        arch_instr.branch_prediction, '''+tick+''', warmup);
'''+x)
    x='  return stop_fetch;'
    src=replace_once(src,x,'''  if (warmup && arch_instr.branch==BRANCH_CONDITIONAL && !std::getenv("NATIVE_FAST")) {
    stop_fetch = arch_instr.branch_taken;
  }
'''+x)
    x='  instr.completed = true;'
    src=replace_once(src,x,x+'\n  if (instr.branch==BRANCH_CONDITIONAL) eligible_ready(instr.instr_id,'+tick+');')
    x='  initialize_instruction();'
    src=replace_once(src,x,'  eligible_tick('+tick+');\n'+x)
    (W/'cpu.cc').write_text(src)
    cxx=os.getenv('CXX','c++');pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    opt=[cxx,'-O3','-std=c++17','-I'+str(champ.work/'monitor'),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include']
    subprocess.run([*opt,'-c',W/'cpu.cc','-o',W/'cpu.o'],cwd=champ.d,check=True)
    bridge()
def bridge():
    cxx=os.getenv('CXX','c++');pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    code=D/'model.cc'
    if 'short' in sys.argv:
        code=W/'model.cc'  # Keep assertion filename strings reproducible.
        proc=subprocess.run(['patch','-s','-o','-',D/'model.cc',D/'short.diff'],check=True,stdout=subprocess.PIPE,cwd=W)
        code.write_bytes(proc.stdout)
        assert champ.sha(code)=='ad9068f53c62a8e6522eb721a597a278784ae77b2b6f4bbef9035dc844f84aa2'
    objs=sorted(champ.od.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(champ.od/'src_ooo_cpu.cc.o')]=W/'cpu.o'
    objs[objs.index(champ.od/'src_generated_environment.cc.o')]=champ.work/'monitor/generated_environment.o'
    objs[objs.index(champ.od/'prefetcher_berti_berti.cc.o')]=root/'scratch/valid/bound/berti.o'
    subprocess.run([cxx,'-O3','-std=c++20','-fwrapv','-Deval_reference','-DTRACK_RANDOM','-I'+str(W),'-I'+str(root/'stability'),'-I'+pkg+'/include','-I'+str(D),'-c',code,'-o',W/'model.o'],check=True)
    for n in champ.names:
        exe=W/(("short-" if "short" in sys.argv else "")+n)
        subprocess.run([cxx,*objs,champ.od/(n+'.o'),W/'model.o','-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=champ.d,check=True)
        print(n,champ.sha(exe),flush=True)
if __name__=='__main__':
    if 'bridge'in sys.argv:bridge()
    else:build()
