"""Observe fetch-to-release timing. Add opt-in early release and physical capacity tests."""
from build import root,d,work,od,names,sha
from guard import out as common
import os,subprocess
out=work/'monitor'
def once(s,x,y):
    if s.count(x)!=1:raise RuntimeError((x,s.count(x)))
    return s.replace(x,y)
def build():
    out.mkdir(exist_ok=True)
    h=(d/'.csconfig/core_inst.cc.inc').read_text()
    target='.register_file_size(288)'
    assert h.count(target)==len(names)
    h='#include <cstdlib>\n'+h.replace(target,'.register_file_size(std::getenv("PAIR_PRF") ? std::atoi(std::getenv("PAIR_PRF")) : 288)')
    (out/'core_inst.cc.inc').write_text(h)
    s=(common/'ooo_cpu.cc').read_text()
    x='bool O3_CPU::do_predict_branch(ooo_model_instr& arch_instr)\n'
    s=once(s,x,'''#include <cstdint>
#include <cstdlib>
#include <cstdio>
// Single CPU, exactly one branch can be blocking fetch at a time.
namespace paired {
struct Phase{
    uint64_t id=0,pc=0;
    uint32_t start=0,decode=0,finish=0,flags=0;
};
static_assert(sizeof(Phase)==32);
struct Observer{
    Phase event{};
    bool early=std::getenv("PAIR_EARLY")!=nullptr;
    FILE*out=nullptr;
    bool active=false;
    Observer(){
        if(auto path=std::getenv("PAIR_LOG")){out=std::fopen(path,"wb");assert(out);}
    }
    void stop(const ooo_model_instr& inst,unsigned now){
        assert(!active);
        active=true;
        event={inst.instr_id,inst.ip.to<uint64_t>(),now,0,0,
           uint32_t((inst.branch==BRANCH_CONDITIONAL)|(inst.branch_taken<<1)|(inst.branch_prediction<<2))};
    }
    void decode(const ooo_model_instr& inst,unsigned now){
        assert(active&&inst.instr_id==event.id&&event.decode==0);
        event.decode=now;
    }
    void finish(const ooo_model_instr& inst,unsigned now,bool decoded){
        assert(active&&inst.instr_id==event.id&&event.decode>=event.start&&now>=event.decode);
        event.finish=now;event.flags|=decoded<<3;
        if(out)assert(fwrite(&event,sizeof(event),1,out)==1);
        active=false;
    }
    ~Observer(){if(out)assert(fclose(out)==0);}
};
static Observer ledger;
}
'''+x)
    s=once(s,'        arch_instr.branch_mispredicted = true;', '''        arch_instr.branch_mispredicted = true;
        paired::ledger.stop(arch_instr,sim_cycle());''')
    s=once(s,'      // These branches detect the misprediction at decode','      paired::ledger.decode(db_entry,sim_cycle());\n      // These branches detect the misprediction at decode')
    s=once(s,'      if ((db_entry.branch == BRANCH_DIRECT_JUMP)', '      if ((paired::ledger.early && db_entry.branch==BRANCH_CONDITIONAL) || (db_entry.branch == BRANCH_DIRECT_JUMP)')
    s=once(s,'        db_entry.branch_mispredicted = 0;', '        paired::ledger.finish(db_entry,sim_cycle(),true);\n        db_entry.branch_mispredicted = 0;')
    s=once(s,'    fetch_resume_time = current_time + BRANCH_MISPREDICT_PENALTY;', '    paired::ledger.finish(instr,sim_cycle(),false);\n    fetch_resume_time = current_time + BRANCH_MISPREDICT_PENALTY;')
    s=once(s,'  auto do_dib_hit = [&, this](auto& dib_entry) {',"""  auto do_dib_hit = [&, this](auto& dib_entry) {
    if (dib_entry.branch_mispredicted) {
      paired::ledger.decode(dib_entry,sim_cycle());
      paired::ledger.event.flags|=16;
      if (paired::ledger.early && dib_entry.branch==BRANCH_CONDITIONAL) {
        paired::ledger.finish(dib_entry,sim_cycle(),true);
        dib_entry.branch_mispredicted=false;
        this->fetch_resume_time=this->current_time+BRANCH_MISPREDICT_PENALTY;
      }
    }""")
    (out/'ooo_cpu.cc').write_text(s)
    pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew');cxx=os.getenv('CXX','c++')
    objs=sorted(od.glob('*.cc.o'))
    for p in [out/'ooo_cpu.cc',d/'src/generated_environment.cc']:
        obj=out/(p.stem+'.o')
        subprocess.run([cxx,'-O3','-std=c++17','-I'+str(out),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-c',p,'-o',obj],cwd=d,check=True)
        objs[objs.index(od/('src_'+p.name+'.o'))]=obj
    for name in names:
        subprocess.run([cxx,*objs,od/(name+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',out/name],cwd=d,check=True)
        print(name,sha(out/name))
if __name__=='__main__':build()
