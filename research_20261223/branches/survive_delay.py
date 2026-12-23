"""Dynamic visibility check in guarded DPC4. All outputs below the current lane."""
from survive_frozen import *
sys.path.insert(0,str(P.parent/'eligible'))
from link import champ,replace_once
out=P/'temp'/'survive_delay';out.mkdir(exist_ok=True)
def build():
 src=(W/'phase/cpu.cc').read_text()
 def add(before,after):
   nonlocal src
   src=replace_once(src,before,after)
 add('#include "ooo_cpu.h"','#include "ooo_cpu.h"\n#include "survive_delay.hh"')
 add('  if (!arch_instr.branch_prediction) {','''  if (arch_instr.ip.to<uint64_t>()==delta_age::feeder) {
    assert(arch_instr.source_memory.size()==1);
    delta_age::train.fetch(arch_instr.instr_id,arch_instr.source_memory[0].to<uint64_t>());
  }
  if (arch_instr.ip.to<uint64_t>()==delta_age::hitpc) {
    assert(arch_instr.branch==BRANCH_CONDITIONAL);
    bool penalty=delta_age::train.charge(arch_instr.instr_id,arch_instr.branch_taken,arch_instr.branch_prediction,
       !warmup&&!always_taken&&predicted_branch_target.to<uint64_t>()!=0&&arch_instr.instr_id<3500000);
    if (penalty) arch_instr.branch_prediction=false;
  }
  if (!arch_instr.branch_prediction) {''')
 add('  return L1D_bus.issue_read(data_packet);','''  bool ok=L1D_bus.issue_read(data_packet);
  if(ok&&lq_entry.ip.to<uint64_t>()==delta_age::feeder)
    delta_age::train.issue(lq_entry.instr_id,lq_entry.virtual_address.to<uint64_t>(),static_cast<unsigned>(current_time.time_since_epoch()/clock_period),false);
  return ok;''')
 add('  instr.completed = true;','''  instr.completed = true;
  if(instr.ip.to<uint64_t>()==delta_age::feeder)
    delta_age::train.issue(instr.instr_id,instr.source_memory[0].to<uint64_t>(),static_cast<unsigned>(current_time.time_since_epoch()/clock_period),true);
  if(instr.ip.to<uint64_t>()==delta_age::hitpc)
    delta_age::train.account(instr.instr_id,static_cast<unsigned>(current_time.time_since_epoch()/clock_period),instr.branch_taken);''')
 # Observer definition must precede operate().
 s=src.index('#include <cstdint>\n#include <cstdlib>\n#include <cstdio>\n// Single CPU')
 e=src.index('bool O3_CPU::do_predict_branch',s)
 ledger=src[s:e]
 src=src[:s]+src[e:]
 add('long O3_CPU::operate()',ledger+'long O3_CPU::operate()')
 add('  initialize_instruction();','''  auto& loss=paired::ledger;
  if (loss.active&&loss.event.pc==delta_age::hitpc&&loss.event.decode&&
      (loss.event.flags&6)==4&&delta_age::train.grant(loss.event.id,static_cast<unsigned>(current_time.time_since_epoch()/clock_period))) {
    for(auto& inst:ROB)if(inst.instr_id==loss.event.id){
       assert(inst.branch_mispredicted&&!inst.branch_taken&&inst.branch_prediction);
       inst.branch_mispredicted=false;
       loss.finish(inst,sim_cycle(),false);
       delta_age::train.early++;
       fetch_resume_time=current_time+BRANCH_MISPREDICT_PENALTY;
       break;
    }
  }
  initialize_instruction();''')
 (out/'cpu.cc').write_text(src)
 cxx=os.getenv('CXX','c++');pkg=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 base=champ.work/'monitor'
 opt=[cxx,'-O3','-std=c++17','-I'+str(base),'-I'+str(P),'-I'+str(P.parent/'eligible'),'-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include']
 subprocess.run([*opt,'-c',out/'cpu.cc','-o',out/'cpu.o'],cwd=champ.d,check=True)
 objs=sorted(champ.od.glob('*.cc.o'));assert len(objs)==39
 objs[objs.index(champ.od/'src_ooo_cpu.cc.o')]=out/'cpu.o'
 objs[objs.index(champ.od/'src_dram_controller.cc.o')]=W/'phase/dram.o'
 objs[objs.index(champ.od/'src_generated_environment.cc.o')]=base/'generated_environment.o'
 objs[objs.index(champ.od/'prefetcher_berti_berti.cc.o')]=P.parent/'scratch/valid/bound/berti.o'
 subprocess.run([cxx,*objs,champ.od/(champ.names[0]+'.o'),'-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',out/'driver'],cwd=champ.d,check=True)
def run(path,profiles):
 ref=next(q for q in csv.DictReader(open('../eligible/later.csv'))if q['case']=='whiskey'and int(q['mode'])==4)
 t=W/'gtrace_last_whiskey_3508192.trace';b=W/'later/whiskey_4.bp';exe=out/'driver'
 assert sha(t)==ref['trace_sha']and sha(b)==ref['bp_sha']
 with open(path,'w')as f:
    print('mode,delay,phase,inst,cycles,miss,blocked,site_block,site_err,llc,tail,total,ordered,forward,good,bad,early,late,peak,cost,ordercost,roi_sha,block_sha,exe_sha',file=f)
    for k,delay,ph in profiles:
       g=lambda suf:out/('r%d_%d_%d.'%(k,delay,ph)+suf)
       env=dict(os.environ,PH_EIGHTHS=str(ph),PH_INPUT=str(b),PH_OUTPUT=str(g('txt')),PAIR_LOG=str(g('hit')),
                SV_MODE=str(k),SV_DELAY=str(delay),SV_STATS=str(g('stats')))
       for z in ['PAIR_PRF','PAIR_EARLY']:env.pop(z,None)
       with g('log').open('w')as log:
          proc=subprocess.run([exe,'--hide-heartbeat','-w','2000000','-i','1500000','--json',g('json'),t],cwd=out,env=env,stdout=log,stderr=log)
       if proc.returncode:raise RuntimeError(g('log').read_text()[-500:])
       roi=json.loads(g('json').read_text())[0]['roi'];c=roi['cores'][0]
       h=hashlib.sha256(json.dumps(roi,sort_keys=True).encode()).hexdigest()
       s=sha(g('hit'))
       if k==ph==0:assert h==ref['roi_sha']and s==ref['block_sha']
       issued,tail=map(int,g('txt').read_text().split(','))
       op=list(struct.iter_unpack('<QQ4I',g('hit').read_bytes()))
       site=[x[4]-x[2]for x in op if x[1]==PC]
       cells=[k,delay,ph,c['instructions'],c['cycles'],sum(c['mispredict'].values()),sum(x[4]-x[2]for x in op),sum(site),len(site),roi['LLC']['LOAD']['miss'][0],tail,*g('stats').read_text().strip().split(','),h,s,sha(exe)]
       print(*cells,sep=',',file=f,flush=True);print(*cells[:-3],flush=True)
if __name__=='__main__':
 if '--skip'not in sys.argv:build()
 if '--build'not in sys.argv:run('survive_delay.csv',[(0,4,0),(2,4,0),(6,4,0),(1,4,0)])
