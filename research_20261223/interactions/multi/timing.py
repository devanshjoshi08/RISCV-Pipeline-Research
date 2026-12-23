"""Check coupled source and destination hazards in privately built CBP25 variants.

MODE bits   1  pre-instruction inputs on GPR load micro-ops
            2  pre-instruction inputs on SIMD-producing micro-ops
            4  RF readiness of repeated destinations equals maximum completion of all pieces
            8  emit correct SIMD load destination(s) while keeping original piece counts
CRACK via ../audit/crack_probe.py controls width policy independently.
"""
import csv, hashlib, os, subprocess, sys, argparse, pathlib, time
sys.dont_write_bytecode=True
from run import inputs, here, base
sys.path.insert(0,str(base/'audit'))
from cbp_probe import build, source_root, COLS, replace_one as sub

def customize(dest):
    reader=dest/'lib/trace_reader.h'
    s=reader.read_text()
    s=sub(s,'        return inst;\n    }\n\n    // Read bytes','''        static const int map_mode=std::getenv("MULTI")?std::atoi(std::getenv("MULTI")):0;
        if((map_mode & 8) && !audit_policy && inst->is_load && inst->D.valid && !inst->D.is_int){
            unsigned outputs=mInstr.mNumOutRegs - mInstr.mBaseUpdReg.has_value();
            if(outputs>1){
                unsigned piece=mProcessedPieces-1;
                for(unsigned i=0;i<outputs;i++){
                    assert(!reg_is_int(mInstr.mOutRegs.at(i)));
                    unsigned length=1+(mInstr.mOutRegsValues.at(2*i+1)!=0);
                    if(piece<length){
                        inst->D.log_reg=mInstr.mOutRegs.at(i);
                        inst->D.value=mInstr.mOutRegsValues.at(2*i+piece);
                        break;
                    }
                    assert(i+1<outputs);
                    piece-=length;
                }
            }
        }
        return inst;
    }

    // Read bytes''')
    reader.write_text(s)
    h=dest/'lib/uarchsim.cc'
    s=h.read_text()
    s=sub(s,'#include "cbp_probe.h"','''#include "cbp_probe.h"
namespace multi {
static uint64_t older=0, earlier=0, later=0, forced=0, maxfix=0, maxdelta=0, n=0;
}''')
    s=sub(s,'   piece = (piece == UINT8_MAX) ? 0 : (piece + 1);','''   piece = (piece == UINT8_MAX) ? 0 : (piece + 1);
   assert(!VP_ENABLE);
   static const auto mode=window_audit::env("MULTI");
   static uint64_t before[RFSIZE]={}, written[RFSIZE]={}, serial=0;
   if(!piece){
       ++serial;
       if(!inst->is_last_piece)std::copy_n(RF,RFSIZE,before);
   }
   multi::n++;
   const bool gpr=inst->is_load && inst->D.valid && inst->D.is_int;
   const bool simd=inst->D.valid && !inst->D.is_int;
   const bool target=(gpr&&(mode&1)) || (simd&&(mode&2));
   auto *rf_input=piece&&target ? before : RF;''')
    a,b=s.rsplit('void uarchsim_t::step(db_t *inst)',1)
    for x in 'ABC':
        expr='exec_cycle = MAX(exec_cycle, RF[inst->'+x+'.log_reg]);'
        b=sub(b,expr,expr.replace(' RF[',' rf_input['))
    b=sub(b,'   const uint64_t observed_ready=exec_cycle;','''   if(piece && target && window_audit::macros>=400000){
       uint64_t old=fetch_cycle + PIPELINE_FILL_LATENCY;
       bool alias=false;
       for(const auto* source:{&inst->A,&inst->B,&inst->C})if(source->valid && source->log_reg!=RFZERO){
           old=std::max<uint64_t>(old,RF[source->log_reg]);
           alias|=written[source->log_reg]==serial;
       }
       multi::older+=alias;
       multi::earlier+=old>exec_cycle;
       multi::later+=old<exec_cycle;
       multi::forced+=old>exec_cycle?old-exec_cycle:0;
       assert(alias||old==exec_cycle);
   }
   const uint64_t observed_ready=exec_cycle;''')
    old='         RF[inst->D.log_reg] = ((pred.speculate && (pred.predicted_value == inst->D.value)) ? fetch_cycle : exec_cycle);'
    b=sub(b,old,'''         auto d=inst->D.log_reg;
         const uint64_t previous=RF[d];
'''+old+'''
         if(written[d]==serial && previous>RF[d] && (mode&4)){
            if(window_audit::macros>=400000){
               multi::maxfix++;
               multi::maxdelta+=previous-RF[d];
            }
            RF[d]=previous;
         }
         written[d]=serial;''')
    s='void uarchsim_t::step(db_t *inst)'.join((a,b))
    s=sub(s,'   window_audit::report(cycle);','''   window_audit::report(cycle);
   std::cout<<"MULTI "<<multi::n<<" "<<multi::older<<" "<<multi::earlier<<" "<<multi::later<<" "<<multi::forced<<" "<<multi::maxfix<<" "<<multi::maxdelta<<std::endl;''')
    # The INFO profile discards the per-event debug strings. Avoid formatting
    # four potentially expensive strings per micro-op and retain every callback.
    assert s.count('activity_trace<<')==4
    s=''.join(line for line in s.splitlines(True) if 'activity_trace<<' not in line)
    h.write_text(s)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--src',type=pathlib.Path,default=source_root())
    p.add_argument('--build',action='store_true')
    p.add_argument('--profiles',nargs='+',default=['large'])
    p.add_argument('--names',nargs='+',default=['int_0_0','fp_2_0','int_5_0','media_1_0','infra_2_0','compress_0_0','web_0_0'])
    p.add_argument('--modes',nargs='+',default=['0:0','0:1','0:6','0:8','0:15'])
    p.add_argument('--configs',nargs='+',default=['default'])
    p.add_argument('--out',required=True)
    a=p.parse_args()
    d=here/'.tmp';d.mkdir(exist_ok=True)
    outf=here/(a.out+'.tmp')
    started=time.monotonic()
    with outf.open('w') as w:
        writer=csv.writer(w,lineterminator='\n')
        writer.writerow(['name','profile','config','crack','mode','sha256','uops','aliased','earlier','later','wait','maxfix','maxwait']+COLS)
        for profile in a.profiles:
            run=d/profile
            if a.build:build(a.src/profile,run,crack=True,customize=customize)
            paths={}
            for origin in ['cbp','cbp_extra']:
                for row in csv.DictReader((base/'inputs'/(origin+'_windows.csv')).open()):
                    if pathlib.Path(row['path']).stem in a.names or a.names==['all'] and row['window']=='0':
                        path=base/'scratch/traces'/origin/row['path']
                        digest=hashlib.sha256(path.read_bytes()).hexdigest();assert digest==row['gzip_sha256']
                        assert path.stem not in paths
                        paths[path.stem]=(path,digest,int(row['instructions']))
            assert a.names==['all'] or set(paths)==set(a.names),(set(paths),set(a.names))
            for name in list(paths) if a.names==['all'] else a.names:
                path,digest,n=paths[name]
                for config in a.configs:
                    args={'default':[],'narrow':['-w','256','-F','8,2,1,1,1','-A','6','-M','3'],'perfect':['-d']}[config]
                    ref={}
                    for trial in a.modes:
                        crack,mode=map(int,trial.split(':'))
                        env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK=str(crack),MULTI=str(mode));env.pop('RECORD_TIMING',None)
                        result=subprocess.run([run/'probe',*args,path],text=True,cwd=run,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
                        if result.returncode:raise RuntimeError(result.stdout[-2600:])
                        def extract(tag):
                            v,=[line for line in result.stdout.splitlines() if line.startswith(tag+' ')]
                            return list(map(int,v.split()[1:]))
                        audit=extract('WINDOW_AUDIT');diagnostic=extract('MULTI')
                        assert audit[0]==n and len(audit)==len(COLS) and len(diagnostic)==7
                        common=(diagnostic[0],audit[6],audit[10])
                        assert ref.setdefault(crack,common)==common
                        writer.writerow([name,profile,config,crack,mode,digest]+diagnostic+audit);w.flush()
                        print(round(time.monotonic()-started,1),profile,name,config,trial,audit[3],audit[7],diagnostic,flush=True)
    outf.replace(here/a.out)
if __name__=='__main__':main()
