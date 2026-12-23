"""Private bounded intervention on the three value-witnessed hidden-write sites."""
from pathlib import Path
import csv,os,sys,subprocess,time,hashlib,tempfile
import pip as test
timing=test.timing;sub=test.sub;here=test.here
def inject(dest):
    test.customize(dest)
    h=dest/'lib/trace_reader.h';s=h.read_text()
    s=sub(s,'    bool gp_pair = false;', '    bool gp_pair = false;\n    int added = 0;')
    s=sub(s,'        return inst;\n    }\n\n    // Read bytes','''        static uint64_t data[32]={};
        static bool known[32]={};
        static int variant=std::getenv("ADD")?std::atoi(std::getenv("ADD")):0;
        if(variant&&inst->is_last_piece&&!inst->D.valid&&!inst->is_store&&!inst->is_load){
            bool z=inst->pc==0xffffd48a9000ULL&&mInstr.mType==InstClass::aluInstClass&&mInstr.mNumInRegs==1
                    &&inst->A.valid&&inst->A.log_reg==3&&known[3]&&!(data[3]&63);
            bool v=(inst->pc==0xffff7fc54480ULL||inst->pc==0xffff7fc54484ULL)
                    &&mInstr.mType==InstClass::fpInstClass&&mInstr.mNumInRegs==3
                    &&inst->A.valid&&inst->B.valid&&inst->C.valid
                    &&inst->A.log_reg==(inst->pc==0xffff7fc54480ULL?23:10)&&inst->B.log_reg==9&&inst->C.log_reg==32
                    &&known[inst->A.log_reg]&&known[9];
            if(z||v){
                inst->added=variant;
                inst->is_store=true;
                inst->insn_class=InstClass::storeInstClass;
                inst->size=z?64:16;
                inst->addr=inst->report_address=z?data[3]:data[inst->A.log_reg]+(data[9]<<3);
                if(z){
                    inst->B.valid=true;
                    inst->B.log_reg=65;
                    inst->B.value=0;
                    inst->B.is_int=true;
                }
            }
        }
        if(inst->D.valid&&inst->D.log_reg<32){
            data[inst->D.log_reg]=inst->D.value;
            known[inst->D.log_reg]=true;
        }
        return inst;
    }

    // Read bytes''')
    h.write_text(s)
    h=dest/'lib/cache.h'
    h.write_text(sub(h.read_text(),'bool pf = false);','bool pf = false, bool install = false);'))
    h=dest/'lib/cache.cc';s=h.read_text()
    s=sub(s,'uint64_t addr, bool pf) {','uint64_t addr, bool pf, bool install) {')
    s=sub(s,'avail = (next_level ?', 'avail = install ? cycle + latency : (next_level ?')
    h.write_text(s)
    h=dest/'lib/uarchsim.cc';s=h.read_text()
    s=sub(s,'namespace digest {','''#include <unordered_map>
namespace diagnostic {
  using U=uint64_t;
  static U inst=0,hit=0,active=0,young=0,wait=0,cross=0;
  struct Stamp{U ag,ready,ret;};
  static std::unordered_map<U,Stamp> byte;
}
namespace digest {''')
    s=sub(s,'      bool inc_sqmiss = false;','''      bool hidden=false,active=false,early=false,delayed=false;
      bool inc_sqmiss = false;''')
    s=sub(s,'         if ((SQ.find(addr) != SQ.end()) && (exec_cycle < SQ[addr].ret_cycle)) {','''         if(!diagnostic::byte.empty()){
            auto it=diagnostic::byte.find(addr);
            if(it!=diagnostic::byte.end()){
                hidden=true;
                auto y=it->second;
                early|=agen_cycle<y.ag;
                active|=exec_cycle<y.ret;
                delayed|=exec_cycle<y.ret&&exec_cycle<y.ready;
            }
         }
         if ((SQ.find(addr) != SQ.end()) && (exec_cycle < SQ[addr].ret_cycle)) {''')
    s=sub(s,'      num_load++;','''      if(window_audit::macros>=400000){
          diagnostic::hit+=hidden;diagnostic::active+=active;
          diagnostic::young+=early;diagnostic::wait+=delayed;
      }
      num_load++;''')
    s=sub(s,'      if (!WRITE_ALLOCATE || PERFECT_CACHE)','''      if(inst->added){
          diagnostic::inst++;
          diagnostic::cross+=(inst->addr>>6)!=((inst->addr+inst->size-1)>>6);
      }
      if (!WRITE_ALLOCATE || PERFECT_CACHE || (inst->added==2&&inst->size==64))''')
    s=sub(s,'         data_cache_cycle = L1.access(exec_cycle, true, inst->addr);','''         data_cache_cycle = L1.access(exec_cycle, true, inst->addr,false,inst->added==3&&inst->size==64);''')
    s=sub(s,'         SQ[addr].exec_cycle = exec_cycle;', '''         if(inst->added)diagnostic::byte[addr]={agen_cycle,exec_cycle,ret_cycle};
         else if(!diagnostic::byte.empty())diagnostic::byte.erase(addr);
         SQ[addr].exec_cycle = exec_cycle;''')
    s=sub(s,'   window_audit::report(cycle);','''   window_audit::report(cycle);
   std::cout<<"HIDDEN "<<diagnostic::inst<<" "<<diagnostic::hit<<" "<<diagnostic::active<<" "<<diagnostic::young<<" "<<diagnostic::wait<<" "<<diagnostic::cross<<std::endl;''')
    h.write_text(s)
    h=dest/'lib/bp.cc';s=h.read_text()
    s=sub(s,'      pred_taken = get_cond_dir_prediction (seq_no, piece, pc, pred_cycle);','''      pred_taken = get_cond_dir_prediction (seq_no, piece, pc, pred_cycle);
      static int replay=std::getenv("REPLAY")?std::atoi(std::getenv("REPLAY")):0;
      if(replay){
         static FILE* tape=fopen("outcomes.bin",replay==1?"wb":"rb");
         if(!tape)std::abort();
         uint64_t row[]={pc,uint64_t(taken),uint64_t(pred_taken)};
         if(replay==1){
             if(fwrite(row,sizeof(row),1,tape)!=1)std::abort();
         }else{
             if(fread(row,sizeof(row),1,tape)!=1||row[0]!=pc||row[1]!=taken)std::abort();
             pred_taken=row[2];
         }
      }''')
    h.write_text(s)
def main():
    out,*names=sys.argv[1:]
    profile=os.environ.get('PROFILE','large')
    path=here.parent/'multi/.tmp'/('hidden-'+profile)
    if not (path/'probe').exists():
        path.parent.mkdir(exist_ok=True)
        timing.build(timing.source_root()/profile,path,crack=True,customize=inject)
    print(profile,hashlib.sha256((path/'probe').read_bytes()).hexdigest(),flush=True)
    files={n:p for group in ('cbp','cbp_extra') for p,n,count in timing.inputs(group,'*') if count==2400000}
    tmp=here/(out+'.tmp');start=time.monotonic()
    with tmp.open('w') as w:
        cw=csv.writer(w,lineterminator='\n')
        cw.writerow('name predictor order add replay hidden read sqactive earlier wait split digest fetch execute'.split()+timing.COLS)
        for n in names:
            p=files[n];media=n.startswith('media')
            with tempfile.TemporaryDirectory(dir=here) as directory:
                order=os.environ.get('ORDER','1')
                trials=[(0,1),(1,2),(1,0)]
                if not media:trials.extend([(2,2),(3,2)])
                digest=None
                for add,replay in trials:
                    env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK='2',MULTI='7',ORDER=order,ADD=str(add),REPLAY=str(replay))
                    env.pop('RECORD_TIMING',None)
                    r=subprocess.run([path/'probe',p],cwd=directory,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                    if r.returncode:raise ValueError(r.stdout[-2000:])
                    def parse(tag):
                        x,=[row for row in r.stdout.splitlines() if row.startswith(tag+' ')]
                        return list(map(int,x.split()[1:]))
                    stats=parse('WINDOW_AUDIT');q=parse('HALVES')[3:];v=parse('HIDDEN')
                    assert len(v)==6 and len(stats)==len(timing.COLS) and stats[0]==2400000
                    if replay==1:digest=q[0]
                    if replay==2:assert q[0]==digest
                    cw.writerow([n,profile,order,add,replay]+v+q+stats);w.flush()
                    print(round(time.monotonic()-start,1),n,add,replay,stats[3],stats[7],v,flush=True)
    tmp.replace(here/out)
if __name__=='__main__':main()
