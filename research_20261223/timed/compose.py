"""Link only the adapted scheduler and predictor objects against guarded DPC4."""
import sys,os,subprocess,hashlib,importlib.util
from pathlib import Path
T=Path(__file__).resolve().parent
root=T.parent
W=root/'scratch/timed'
# Both input lanes have a file called build.py. Keep the ChampSim module
# isolated from the CBP helpers' concrete module search path.
def from_file(p):
    spec=importlib.util.spec_from_file_location('build_champ',p)
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
champ=from_file(root/'correction/build.py')
sys.path.insert(0,str(root/'witness'))
from build_ledger import prepare,replace_once
def compile_all():
    W.mkdir(exist_ok=True,parents=True)
    ref=prepare(True).parent/'ref.h'
    scheduler=champ.work/'monitor/ooo_cpu.cc'
    s=scheduler.read_text()
    s=replace_once(s,'#include "ooo_cpu.h"','''#include "ooo_cpu.h"
extern "C" bool timed_direction(uint64_t,uint64_t,int,bool,uint64_t,bool,bool,unsigned,bool);
extern "C" void timed_ready(uint64_t,unsigned);
extern "C" void timed_tick(unsigned);
static_assert(BRANCH_DIRECT_JUMP==0 && BRANCH_CONDITIONAL==2 && BRANCH_RETURN==5 && NOT_BRANCH==7);
''')
    tick='static_cast<unsigned>(current_time.time_since_epoch()/clock_period)'
    # Preserve every ordinary BTB training callback, target lookup and the
    # independent perceptron state used for unsupported instruction classes.
    x='  if (!arch_instr.branch_prediction) {'
    s=replace_once(s,x,'''  arch_instr.branch_prediction = timed_direction(arch_instr.instr_id, arch_instr.ip.to<uint64_t>(), arch_instr.branch,
        arch_instr.branch_taken, arch_instr.branch_target.to<uint64_t>(), always_taken, arch_instr.branch_prediction, '''+tick+''',warmup);
'''+x)
    x='  instr.completed = true;'
    s=replace_once(s,x,x+'\n  if (instr.branch==BRANCH_CONDITIONAL) timed_ready(instr.instr_id,'+tick+');')
    x='  initialize_instruction();'
    s=replace_once(s,x,'  timed_tick('+tick+');\n'+x)
    (W/'cpu.cc').write_text(s)
    cxx=os.getenv('CXX','c++');pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    opt=[cxx,'-O3','-std=c++17','-I'+str(champ.work/'monitor'),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include']
    subprocess.run([*opt,'-c',W/'cpu.cc','-o',W/'cpu.o'],cwd=champ.d,check=True)
    objs=sorted(champ.od.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(champ.od/'src_ooo_cpu.cc.o')]=W/'cpu.o'
    objs[objs.index(champ.od/'src_generated_environment.cc.o')]=champ.work/'monitor/generated_environment.o'
    for banks in [20,19]:
        wd=W/str(banks);wd.mkdir(exist_ok=True)
        body=replace_once(ref.read_text(),'#define NBANKHIGH 20 ','#define NBANKHIGH '+str(banks)+' ')
        (wd/'ref.h').write_text(body)
        subprocess.run([cxx,'-O3','-std=c++20','-fwrapv','-Deval_reference','-DTRACK_RANDOM','-I'+str(wd),'-I'+str(root/'stability'),'-I'+str(root/'witness'),'-I'+pkg+'/include','-c',T/'bridge.cc','-o',wd/'bridge.o'],check=True)
        for n in champ.names:
            exe=wd/n
            subprocess.run([cxx,*objs,champ.od/(n+'.o'),wd/'bridge.o','-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=champ.d,check=True)
            print(banks,n,champ.sha(exe),flush=True)
if __name__=='__main__':compile_all()
