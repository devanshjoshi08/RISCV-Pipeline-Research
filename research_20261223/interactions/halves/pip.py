"""Paired address mapping intervention in the unprivileged CBP25 simulator."""
from pathlib import Path
import csv,os,sys,subprocess,time,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'multi'));sys.dont_write_bytecode=True
import timing
sub=timing.sub
def customize(dest):
    timing.customize(dest)
    h=dest/'lib/trace_reader.h'
    s=h.read_text()
    s=sub(s,'    bool is_last_piece;', '''    bool is_last_piece;
    uint64_t report_address = 0;
    bool gp_pair = false;
    bool line_split = false;''')
    s=sub(s,'        inst->size = std::max((uint64_t)1, (uint64_t)mSizeFactor);','''        inst->size = std::max((uint64_t)1, (uint64_t)mSizeFactor);
        inst->report_address=inst->addr;
        static const int order=std::getenv("ORDER")?std::atoi(std::getenv("ORDER")):0;
        if((inst->is_store||inst->is_load)&&mMemPieces==2&&(mSizeFactor==4||mSizeFactor==8)){
            auto gpr=[](int r){return r<31||r==65;};
            const unsigned source=1+mInstr.mHasRegOffset;
            bool pair=inst->is_store?
                mInstr.mNumInRegs==source+2&&gpr(mInstr.mInRegs[source])&&gpr(mInstr.mInRegs[source+1]):
                mInstr.mNumOutRegs==2+base_update_reg_present&&mInstr.mOutRegs[0]<31&&mInstr.mOutRegs[1]<31;
            if(pair){
                assert(mProcessedPieces<2);
                inst->gp_pair=true;
                inst->line_split=(mInstr.mEffAddr>>6)!=((mInstr.mEffAddr+2*mSizeFactor-1)>>6);
                const auto alt=1-mProcessedPieces;
                const auto descending=mInstr.mEffAddr+alt*mSizeFactor;
                if(order==1||order==3)inst->report_address=descending;
                if(order==1||order==4)inst->addr=descending;
                if(order==2){
                    if(inst->is_load){
                        inst->D.log_reg=mInstr.mOutRegs[alt];
                        inst->D.value=mInstr.mOutRegsValues.at(alt);
                    }else{
                        auto& reg=mInstr.mHasRegOffset?inst->C:inst->B;
                        assert(reg.valid);
                        reg.log_reg=mInstr.mInRegs.at(source+alt);
                    }
                }
            }
        }''')
    h.write_text(s)
    h=dest/'lib/uarchsim.cc';s=h.read_text()
    s=sub(s,'        _current_execute_info.mem_va.emplace(inst->addr);','        _current_execute_info.mem_va.emplace(inst->report_address);')
    s=sub(s,'namespace multi {','''namespace digest {
    using U=uint64_t;
    static U loads=0,stores=0,lines=0,branch=0,fetch=0,execute=0;
    static inline void step(U&h,U x){h=(h^(x+0x9e3779b97f4a7c15ULL))*0x9e3779b185ebca87ULL;}
}
namespace multi {''')
    s=sub(s,'   window_audit::sample(inst->pc,predict_cycle,exec_cycle,no_miss_fetch,fetch_cycle,observed_issue,','''   if(inst->gp_pair){
       digest::loads+=inst->is_load;digest::stores+=inst->is_store;digest::lines+=inst->line_split;
   }
   if(is_cond_br(inst->insn_class)){
       digest::step(digest::branch,inst->pc ^ br_mispred);
   }
   digest::step(digest::fetch,predict_cycle);
   digest::step(digest::execute,exec_cycle);
   window_audit::sample(inst->pc,predict_cycle,exec_cycle,no_miss_fetch,fetch_cycle,observed_issue,''')
    s=sub(s,'   window_audit::report(cycle);','''   window_audit::report(cycle);
   std::cout<<"HALVES "<<digest::loads<<" "<<digest::stores<<" "<<digest::lines<<" "<<digest::branch<<" "<<digest::fetch<<" "<<digest::execute<<std::endl;''')
    h.write_text(s)
def main():
    out,trials,*names=sys.argv[1:]
    profile=os.environ.get('PROFILE','pip')
    path=here.parent/'multi/.tmp'/('halves-'+profile)
    if not (path/'probe').exists():
        path.parent.mkdir(exist_ok=True)
        timing.build(timing.source_root()/profile,path,crack=True,customize=customize)
    print(profile,hashlib.sha256((path/'probe').read_bytes()).hexdigest(),flush=True)
    files={n:p for group in ('cbp','cbp_extra') for p,n,count in timing.inputs(group,'*' if any(not x.endswith('_0') for x in names) else '0') if count==2400000}
    tmp=here/(out+'.tmp');start=time.monotonic()
    with tmp.open('w') as w:
        cw=csv.writer(w,lineterminator='\n')
        cw.writerow('name predictor crack multi mode pairloads pairstores split dir fetch execute'.split()+timing.COLS)
        for n in names or files:
            p=files[n]
            for t in trials.split(','):
                crack,multi,mode=t.split('.')
                env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK=crack,MULTI=multi,ORDER=mode)
                env.pop('RECORD_TIMING',None)
                r=subprocess.run([path/'probe',p],cwd=path,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                if r.returncode:raise ValueError(r.stdout[-2000:])
                def parse(tag):
                    x,=[row for row in r.stdout.splitlines() if row.startswith(tag+' ')]
                    return list(map(int,x.split()[1:]))
                stats=parse('WINDOW_AUDIT');q=parse('HALVES')
                assert len(q)==6 and len(stats)==len(timing.COLS) and stats[0]==2400000
                assert all(x%2==0 for x in q[:3])
                q[:3]=[x//2 for x in q[:3]]
                cw.writerow([n,profile,crack,multi,mode]+q+stats);w.flush()
                print(round(time.monotonic()-start,1),n,t,stats[3],stats[7],q[:4],flush=True)
    tmp.replace(here/out)
if __name__=='__main__':main()
