"""Calibrate a change to GPR pair mapping against pinned CBP 2025."""
import csv,sys,os,subprocess,hashlib,tempfile
from pathlib import Path
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here.parent/'audit'))
from cbp_probe import source_root,build,COLS,replace_one as sub
def patch(d):
    p=d/'lib/trace_reader.h';src=p.read_text()
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='a66ebc1f892c67e26b460295e13eafc6bfa7105b99860e3c16c96eb92cfa3b32'
    src=sub(src,'    bool is_last_piece;','    bool is_last_piece;\n    bool paired_gpr,pair_cross;\n    uint64_t mirror;')
    key='        inst->addr = mInstr.mEffAddr + (mProcessedPieces * mSizeFactor);'
    src=sub(src,key,key+'''
        static const unsigned mapping = std::getenv("PAIRMAP")?std::atoi(std::getenv("PAIRMAP")):0;
        const auto gpr=[](const uint8_t r){return r<32||r==65;};
        bool pair = (inst->is_load||inst->is_store) && (mMemPieces==2) && (mSizeFactor==4||mSizeFactor==8);
        if(pair && inst->is_load)
            pair=gpr(mInstr.mOutRegs.at(0))&&gpr(mInstr.mOutRegs.at(1));
        if(pair && inst->is_store){
            const auto idx=1+mInstr.mHasRegOffset;
            pair=gpr(mInstr.mInRegs.at(idx))&&gpr(mInstr.mInRegs.at(idx+1));
        }
        inst->paired_gpr=pair;
        inst->mirror=pair?mInstr.mEffAddr+((1-mProcessedPieces)*mSizeFactor):inst->addr;
        inst->pair_cross=(inst->mirror>>6)!=(inst->addr>>6);
        if(pair && ((inst->is_load&&(mapping&1))||(inst->is_store&&(mapping&2)))){
            if(mapping&4){
               // Alternative preserving address-ascending piece order.
               if(inst->is_load){
                  inst->D.log_reg=mInstr.mOutRegs.at(1-mProcessedPieces);
                  inst->D.value=mInstr.mOutRegsValues.at(1-mProcessedPieces);
               } else {
                  auto& val=mInstr.mHasRegOffset?inst->C:inst->B;
                  val.log_reg=mInstr.mInRegs.at(1+mInstr.mHasRegOffset+1-mProcessedPieces);
               }
            } else inst->addr=inst->mirror;
        }''')
    p.write_text(src)
    p=d/'lib/uarchsim.cc';src=p.read_text()
    src=sub(src,'#include "cbp_probe.h"','''#include "cbp_probe.h"
namespace pairmap {
  static const bool base=window_audit::env("PAIRMAP")==0;
  static uint64_t uops=0,pairL=0,pairS=0,crossL=0,crossS=0,changedL=0,changedSC=0,largerSQ=0,smallerSQ=0,wait=0,save=0;
  static std::unordered_map<uint64_t,store_queue_t> alternative;
}'''.replace('std::unordered_map<uint64_t,store_queue_t>','std::unordered_map<uint64_t,std::pair<uint64_t,uint64_t>>'))
    k='   piece = (piece == UINT8_MAX) ? 0 : (piece + 1);'
    src=sub(src,k,k+'''
   if(window_audit::macros>=400000){
      pairmap::uops++;
      if(inst->paired_gpr && piece==0){
         const bool cross=inst->pair_cross;
         if(inst->is_load){pairmap::pairL++;pairmap::crossL+=cross;}
         if(inst->is_store){pairmap::pairS++;pairmap::crossS+=cross;}
      }
   }''')
    k='      assert(temp_cycle >= exec_cycle);'
    src=sub(src,k,'''      if(pairmap::base && window_audit::macros>=400000 && (inst->addr>>6)==(inst->mirror>>6)){
          uint64_t changed=0;
          for(uint64_t q=0;q<inst->size;q++){
             auto it=pairmap::alternative.find(inst->mirror+q);
             auto avail=it!=pairmap::alternative.end()&&exec_cycle<it->second.second?
                          std::max(exec_cycle,it->second.first):data_cache_cycle;
             changed=std::max(changed,avail);
          }
          if(changed!=temp_cycle){
              if(inst->paired_gpr)pairmap::changedL++;else pairmap::changedSC++;
              if(changed>temp_cycle){pairmap::largerSQ++;pairmap::wait+=changed-temp_cycle;}
              else {pairmap::smallerSQ++;pairmap::save+=temp_cycle-changed;}
          }
      }
'''+k)
    k='         SQ[addr].ret_cycle = ret_cycle;'
    src=sub(src,k,k+'''
         if(pairmap::base)pairmap::alternative[inst->mirror+i]={exec_cycle,ret_cycle};''')
    k='   window_audit::report(cycle);'
    src=sub(src,k,k+'''
   {
       using namespace pairmap;
       std::cout<<"PAIR";
       for(auto x:{uops,pairL,pairS,crossL,crossS,changedL,changedSC,largerSQ,smallerSQ,pairmap::wait,save})std::cout<<" "<<x;
       std::cout<<std::endl;
   }''')
    assert src.count('activity_trace<<')==4
    src=''.join(line for line in src.splitlines(True) if 'activity_trace<<' not in line)
    p.write_text(src)
def run():
    prof=os.getenv('PROFILE','large')
    work=here/'.build'/('pairnative_'+prof+('_fixed' if __name__!='__main__' else ''))
    if '--build' in sys.argv or not work.exists():
        import shutil
        tmp=Path(tempfile.mkdtemp(dir=here/'.build'))/'new'
        build(source_root()/prof,tmp,customize=patch)
        if work.exists():work.rename(tmp.with_name('previous'))
        tmp.rename(work)
    files={}
    for source in ['cbp','cbp_extra']:
        for r in csv.DictReader((here.parent/'inputs'/(source+'_windows.csv')).open()):
            path=here.parent/'scratch/traces'/source/r['path']
            files[path.stem]=(path,r['gzip_sha256'],int(r['instructions']))
    result=csv.writer(sys.stdout,lineterminator='\n')
    result.writerow(['name','profile','config','mode','digest','uops','pairL','pairS','crossL','crossS','changedL','changedOther','later','earlier','positive','negative',*COLS])
    for name in sys.argv[1:]:
      if name.startswith('--'):continue
      path,digest,n=files[name];assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
      for cfg in os.getenv('CONFIG','default').split(','):
        args={'default':[],'narrow':['-w','256','-F','8,2,1,1,1','-A','6','-M','3'],'perfect':['-d']}[cfg]
        const=None
        for mode in os.getenv('MODES','0,3').split(','):
          env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',PAIRMAP=mode)
          env.pop('RECORD_TIMING',None)
          p=subprocess.run([work/'probe',*args,path],text=True,cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
          if p.returncode:raise RuntimeError(p.stdout[-2000:])
          def extract(code):
             row,=[line for line in p.stdout.splitlines()if line.startswith(code+' ')]
             return list(map(int,row.split()[1:]))
          scores=extract('WINDOW_AUDIT');pair=extract('PAIR')
          assert scores[0]==n and len(scores)==len(COLS)
          same=(pair[0],scores[6],scores[10])
          assert const is None or const==same
          const=same
          result.writerow([name,prof,cfg,mode,digest,*pair,*scores]);sys.stdout.flush()
if __name__=='__main__': run()
