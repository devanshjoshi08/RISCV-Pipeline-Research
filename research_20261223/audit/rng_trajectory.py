"""Stock-scheduler test of PIP random allocation coupling under matched perturbations."""
import argparse,sys,csv,struct,subprocess,hashlib,os,tempfile
from pathlib import Path
from delta_probe import build_lib,compile_bp,source_root,HERE,sub,check
from trajectory_perturb import inject,compare,MODES,FIELDS
RNG=['original','latched','local','interval']
EXTRA='rng stock width common_seed missing_operands base_draws trial_draws same_events changed_draws position_changes changed_equal_position changed_tokens shared_changed_before unique_events prefix_event_matches first_draw_kind first_draw_query first_draw_phase first_draw_phase_other first_draw_site'.split()
def patch(d,name):
    p=d/'cbp2016_tage_sc_l.h';s=p.read_text()
    s=sub(s,'uint64_t Seed;',r'''uint64_t Seed;
static const uint64_t rq_mode=::bdp::opt("RNG_MODE");
static const uint64_t rq_interval=::bdp::opt("RNG_INTERVAL",4096);
static const uint64_t rq_init=::bdp::opt("RNG_INITIAL",0);
static uint64_t rq_previous=0,rq_macro=0,rq_path=0,rq_ptr=0,rq_counter=0;
static uint32_t rq_count=0,rq_callback=0;
static FILE* rq_out(){
    static FILE* f=std::fopen(std::getenv("RNG_LOG"),"wb");
    if(!f)std::abort();
    return f;
}
''')
    msg='            const auto& pred_time_history = pred_time_histories.at(pred_hist_key);'
    s=sub(s,msg,msg+r'''
            rq_macro=::bdp::get(seq_no).macro;rq_count=0;rq_callback=1;
            rq_path=uint64_t(pred_time_history.phist);rq_ptr=uint64_t(int64_t(pred_time_history.ptghist));
            if(rq_mode==2){
                // Per-event stream independent of resolution order and branch use.
                Seed=(seq_no+1u)*6364136223846793005ull+PC*1442695040888963407ull+rq_init;
            }else if(rq_mode==3){
                // Periodic common reset on fetched count, monotonic even with OOO updates.
                const uint64_t period=::bdp::macro/rq_interval;
                if(period!=rq_previous){Seed=rq_init;rq_previous=period;}
            }
''')
    hook='            HistoryUpdate (PC, brtype, pred_taken, taken, nextPC);'
    check(s.count(hook)==2,'history callback count')
    s=s.replace(hook,r'''
            rq_macro=::bdp::get(seq_no).macro;rq_count=0;rq_callback=0;
            rq_path=uint64_t(active_hist.phist);rq_ptr=uint64_t(int64_t(active_hist.ptghist));
            if(rq_mode==2){
                Seed=(seq_no+1u)*6364136223846793005ull+PC*1442695040888963407ull+rq_init+0x9e3779b97f4a7c15ull;
            }else if(rq_mode==3){
                const uint64_t period=::bdp::macro/rq_interval;
                if(period!=rq_previous){Seed=rq_init;rq_previous=period;}
            }
            HistoryUpdate (PC, brtype, pred_taken, taken, nextPC);
            rq_macro=0;
''',1)
    s=sub(s,'            pred_time_histories.erase(pred_hist_key);','            pred_time_histories.erase(pred_hist_key);rq_macro=0;')
    s=sub(s,'int MYRANDOM ()','int MYRANDOM (unsigned site)')
    s=s.replace('MYRANDOM ()','MYRANDOM (__LINE__)')
    s=sub(s,'            Seed++;',r'''            const uint64_t starting=Seed;
            const bool latch=rq_mode==1||rq_mode==2;
            const uint64_t path=latch?rq_path:uint64_t(active_hist.phist);
            const uint64_t ptr=latch?rq_ptr:uint64_t(int64_t(active_hist.ptghist));
            Seed++;''')
    s=sub(s,'Seed ^= active_hist.phist;','Seed ^= path;')
    s=sub(s,'Seed ^= (int64_t)active_hist.ptghist;','Seed ^= ptr;')
    s=sub(s,'            return (Seed & 0xFFFFFFFF);',r'''            struct Draw{uint64_t start,path,ptr;uint32_t macro,phase,site,draw;};
            static_assert(sizeof(Draw)==40);
            if(rq_macro==0||rq_count>=128)std::abort();
            Draw r{starting,path,ptr,uint32_t(rq_macro),uint32_t(::bdp::macro),uint32_t(256*site+128*rq_callback+rq_count++),uint32_t(Seed)};
            if(std::fwrite(&r,sizeof(r),1,rq_out())!=1)std::abort();
            return (Seed & 0xFFFFFFFF);''')
    s=s.replace('Seed = 0;','Seed = rq_init;')
    p.write_text(s)
def draws(base,test,row):
    record=struct.Struct('<QQQIIII');size=record.size
    check(len(base)%size==0 and len(test)%size==0,'incomplete draw stream')
    na,nb=len(base)//size,len(test)//size
    z=dict(base_draws=na,trial_draws=nb,same_events=0,unique_events=0,position_changes=0,changed_equal_position=0,changed_tokens=0,changed_draws=0,shared_changed_before=0,first_draw_kind='equal',prefix_event_matches=0)
    if base==test:
        z['same_events']=z['prefix_event_matches']=na
        return z
    first=row.get('macro',0)+row.get('first_changed_after',0) if row.get('first_changed_after') else 2400001
    # Match by architectural ordinal, callsite and callback phase.
    ix={((r[3]<<24)|(r[5]>>7)):i*size for i,r in enumerate(record.iter_unpack(base))}
    check(len(ix)==na,'repeated draw identity in reference')
    for r in record.iter_unpack(test):
        off=ix.pop((r[3]<<24)|(r[5]>>7),-1)
        if off<0: continue
        l=record.unpack_from(base,off)
        z['same_events']+=1
        if l[1]!=r[1] or l[2]!=r[2]:z['changed_tokens']+=1
        if l[5]!=r[5]:z['position_changes']+=1
        if l[-1]!=r[-1]:
            z['changed_draws']+=1
            if l[5]==r[5]:z['changed_equal_position']+=1
            if max(l[4],r[4])<first:z['shared_changed_before']+=1
    z['unique_events']=na+nb-2*z['same_events']
    for l,r in zip(record.iter_unpack(base),record.iter_unpack(test)):
        if (l[3],l[5]>>7)!=(r[3],r[5]>>7):reason='event'
        elif l[5]!=r[5]:reason='slot'
        elif l[0]!=r[0]:reason='state'
        elif l[1:3]!=r[1:3]:reason='history'
        elif l[-1]!=r[-1]:raise ValueError((l,r))
        else:z['prefix_event_matches']+=1;continue
        z.update(first_draw_kind=reason,first_draw_query=l[3],first_draw_phase=l[4],first_draw_phase_other=r[4],first_draw_site=l[5]//256);break
    return z
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root()/'large');p.add_argument('--archives',type=Path,default=HERE/'.cbp_external')
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch/traces/cbp')
    p.add_argument('--windows',nargs='+',default=['web_0_0','int_0_0'])
    p.add_argument('--seeds',nargs='+',type=int,default=[700000,1600000])
    p.add_argument('--modes',nargs='+',choices=MODES[1:],default=['delay'])
    p.add_argument('--rng',nargs='+',choices=RNG,default=RNG[:3])
    p.add_argument('--profile',default='pip');p.add_argument('--corrected',action='store_true')
    p.add_argument('--interval',type=int,default=4096);p.add_argument('--init',type=int,default=0)
    a=p.parse_args();check(min(a.seeds)>400000 and max(a.seeds)<2400000,'invalid ordinals')
    writer=csv.DictWriter(sys.stdout,fieldnames=FIELDS+EXTRA+['input_sha256'],restval=0,lineterminator='\n');writer.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        t=Path(t);lib=t/'base';build_lib(a.src,lib,not a.corrected,False,True,True,inject)
        d=t/a.profile;compile_bp(lib,a.profile,d,a,patch)
        for trace in a.windows:
            file=(a.root/(trace+'.gz')).resolve()
            digest=hashlib.sha256(file.read_bytes()).hexdigest()
            dest=t/'test.bin';log=t/'rng.bin'
            for strategy in a.rng:
                for seed,mode in [(0,'noop')]+[(s,m) for s in a.seeds for m in a.modes]:
                    env=dict(os.environ,CRACK='2',DELTA_SIZE='256',DELTA_LAG='2',DELTA_LIVE='0',DELTA_VIEW='0',DELTA_PC='0',SOURCE_MODE='0',DBRANCHES=str(dest),ROI_ONLY='0',THRESHOLD=str(seed),ACTION=str(MODES.index(mode)),RNG_MODE=str(RNG.index(strategy)),RNG_LOG=str(log),RNG_INITIAL=str(a.init),RNG_INTERVAL=str(a.interval))
                    r=subprocess.run([d/'probe',file],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                    check(r.returncode==0,(trace,mode,seed,r.stdout[-1000:]))
                    info,=[list(map(int,line.split()[1:])) for line in r.stdout.splitlines() if line.startswith('DBASE ')]
                    body=dest.read_bytes();raw=log.read_bytes()
                    if mode=='noop':
                        base=body;baseline_rng=raw
                        n=next(int(line.split()[4])for line in r.stdout.splitlines() if line.startswith('BDELT 0 0 '))
                        row=dict(base_errors=n,roi_cycles=info[6],roi_fetch=info[5],warm_fingerprint=info[8])
                    y=compare(base,body,seed,mode,row,info,not a.corrected)
                    z=draws(baseline_rng,raw,y)
                    if strategy=='local':check(z['changed_equal_position']==0 and z['changed_tokens']==0,(trace,mode,z))
                    writer.writerow(dict(y,**z,profile=a.profile,trace=trace,rng=strategy,stock=int(not a.corrected),width=a.interval,common_seed=a.init,missing_operands=info[2],input_sha256=digest));sys.stdout.flush()
                    print(trace,strategy,seed,mode,*[y.get(k,0)for k in ['baseline_errors','extra','repaired','first_changed_after','unchanged_tail','cycle_delta']],*[z[k] for k in ['first_draw_kind','shared_changed_before','changed_draws','unique_events']],file=sys.stderr,flush=True)
if __name__=='__main__':main()
