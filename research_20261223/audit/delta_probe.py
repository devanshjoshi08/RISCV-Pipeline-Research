"""Independent callback-driven operand-difference replay on copied CBP2025 engines."""
import os,sys,hashlib,csv,shutil,subprocess,tempfile,argparse
from pathlib import Path
from cbp_probe import source_root,HERE,check,replace_one as sub
from crack_probe import patch_reader
from prefix_probe import make,overlay
variants='old unit linear bounded near exit sign select'.split()
fields='pc stage branches base_errors issued_errors idiom_selected idiom_changed pre_idiom_errors available paired stable one_step over32 max_distance completed valid flags2 equal exact_delta exact_sign scored_deltas'.split()+[a+'_'+b for a in variants for b in ('n','saved','lost')]
other='cycles checked_operands missing_operands mismatch_operands stale_updates'.split()
def build_lib(src,d,stock,events=False,rank=False,trajectory=False,intervention=None):
    shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.o','*.a','*.log','*.bin','test','.git','sample_traces'))
    if stock:make(['git','apply','--whitespace=nowarn','-R',HERE/'cbp_baseline.diff'],d)
    lib=d/'lib';shutil.copy(HERE/'delta_probe.h',lib)
    if events:
        import anchor_hooks
        anchor_hooks.patch(lib/'delta_probe.h')
    if rank:
        import rank_callbacks
        rank_callbacks.patch(lib/'delta_probe.h')
    if trajectory:
        import rank_trajectory
        rank_trajectory.patch(lib/'delta_probe.h')
    patch_reader(lib/'trace_reader.h')
    p=lib/'uarchsim.cc';s=p.read_text()
    if not stock:
        i=s.index('   {\n#ifdef NDEBUG\n#error Keep assertions enabled')
        j=s.index('   if(is_branch)\n',i)
        s=s[:i]+s[j:]
    if trajectory:s=rank_trajectory.sim(s)
    if intervention:s=intervention(lib/'delta_probe.h',s)
    s=s.replace('activity_trace<<','if(LOG_LEVEL)activity_trace<<')
    for fn,code in [
     ('notify_instr_fetch','bdp::fetch(seq_no,piece,inst->pc,fetch_cycle);'),
     ('notify_instr_decode','bdp::decode(window_entry.seq_no,window_entry.exec_info.dec_info);'),
     ('notify_instr_execute_resolve','bdp::execute(window_entry.seq_no,window_entry.exec_info,current_cycle);'),
     ('notify_instr_commit','bdp::retire(w.seq_no,w.exec_info,current_cycle);')]:
        s=sub(s,fn+'(',code+'\n            '+fn+'(')
    s=sub(s,'   BP.output_periodic_info(num_insts_per_epoch, num_cycles_per_epoch);','   bdp::report(cycle);\n   BP.output_periodic_info(num_insts_per_epoch, num_cycles_per_epoch);')
    p.write_text('#include "delta_probe.h"\n'+s)
    p=lib/'bp.cc';p.write_text('#include "delta_probe.h"\n'+sub(p.read_text(),'      misp = (pred_taken != taken);','''      pred_taken = bdp::predict(seq_no,pc,pred_taken);
      bdp::score(seq_no,pred_taken,taken);
      misp = (pred_taken != taken);'''))
    make(['make','-C','lib','-j1'],d)
def compile_bp(lib,name,d,a,predictor_hook=None):
    condition=name
    if name in ('pip-exec','pip-noidiom'):name='pip'
    shutil.copytree(lib,d);overlay(name,d,a.archives)
    files=['cond_branch_predictor_interface.cc']
    if name in ('runlts','lvcp'):files+=['my_cond_branch_predictor.cc']
    if name=='pip':
        files+=sorted((d/'idioms').glob('[a-z]*.cc'))
        p=d/files[0];s=p.read_text()
        s=sub(s,'    if (idiot_pred.has_value())','''    bdp::known_alt=true;bdp::idiom=idiot_pred.has_value();bdp::under=my_prediction;
    if (idiot_pred.has_value())''')
        if condition=='pip-exec':
            s=sub(s,'    idiot.spec_update(uop_tracker.lookup_id(seq_no, piece), std::make_pair(pc, piece), resolve_dir, pred_dir, my_prediction);','    // Delay tracker feedback to execute for a sensitivity experiment.')
            action='    idiot.notify_execute(uop_tracker.lookup_id(seq_no, piece), std::make_pair(pc, piece), uop, _exec_info);'
            s=sub(s,action,"""    if(is_cond_br(_exec_info.dec_info.insn_class))
        idiot.spec_update(uop.id, std::make_pair(pc, piece), _exec_info.taken.value(), pred_dir, cond_predictions_[uop.id % uop_max]);
"""+action)
        if condition=='pip-noidiom':
            s=sub(s,'    if (idiot_pred.has_value())','    if (false && idiot_pred.has_value())')
        p.write_text('#include "lib/delta_probe.h"\n'+s)
    if predictor_hook:predictor_hook(d,name)
    make([os.getenv('CXX','c++'),'-O3','-std=c++17','-I.','-w','-DNDEBUG','-include','algorithm','-include','vector','-include','cassert',*files,'lib/libcbp.a','-lz','-o','probe'],d)
def main():
    global fields,variants,other
    import rank_callbacks
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root()/'large')
    p.add_argument('--archives',type=Path,default=HERE/'.cbp_external')
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch/traces/cbp')
    p.add_argument('--windows',nargs='+',default=['compress_0_0','int_0_0','compress_0_1','int_0_1'])
    p.add_argument('--profiles',nargs='+',default=['large','pip'])
    p.add_argument('--policies',nargs='+',type=int,choices=[0,1,2],default=[2])
    p.add_argument('--entries',nargs='+',type=int,default=[0])
    p.add_argument('--lag',type=int,default=1)
    p.add_argument('--rank',action='store_true')
    p.add_argument('--trajectory',action='store_true')
    p.add_argument('--roi-only',action='store_true')
    p.add_argument('--stream',type=Path)
    p.add_argument('--live',choices=['off']+variants+rank_callbacks.variants,default='off')
    p.add_argument('--stage',choices=['exec','retire'],default='exec')
    p.add_argument('--pc',type=str,default='0')
    p.add_argument('--source',type=int,choices=[0,1,2,3],default=0)
    p.add_argument('--stock',action='store_true')
    p.add_argument('--events',type=Path)
    p.add_argument('--watch',nargs='+',default=['0xffffdfdf0814','0xffffdfdf0988','0xfffff21fb738','0xfffff21fcc78','0xfffff21fe14c','0xffff7fc5450c','0xffff7fd96d50','0xaaaaab347ef8','0xaaaaab34804c','0xaaaaab3483b4'])
    a=p.parse_args()
    if a.trajectory or a.roi_only or a.stream:
        import rank_trajectory
        a.trajectory=a.rank=True
        if a.stream:
            assert len(a.entries)==1 and a.live=='off'
            a.stream.mkdir(exist_ok=True,parents=True)
    if a.rank:
        if a.events:p.error('--rank cannot be combined with --events')
        variants=variants+rank_callbacks.variants
        fields=fields+[mode+'_'+k for mode in rank_callbacks.variants for k in ('n','saved','lost')]
        other=other+rank_callbacks.extra
        if a.trajectory:other+=rank_trajectory.extra
    elif a.live in rank_callbacks.variants:p.error('--rank required')
    if a.events:
        import gzip
        a.events.mkdir(exist_ok=True,parents=True)
        assert len(a.entries)==1 and a.entries==[0] and not a.stock and a.live=='off'

    writer=csv.DictWriter(sys.stdout,fieldnames='profile trace policy input_sha256 stock entries lag live view target source'.split()+other+fields,lineterminator='\n');writer.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        t=Path(t);lib=t/'base';build_lib(a.src,lib,a.stock,a.events is not None,a.rank,a.trajectory)
        for name in a.profiles:
            d=t/name;compile_bp(lib,name,d,a)
            for group in a.windows:
                data=(a.root/(group+'.gz')).resolve()
                h=hashlib.sha256(data.read_bytes()).hexdigest()
                for policy in a.policies:
                  for entries in a.entries:
                    env=dict(os.environ,CRACK=str(policy),DELTA_SIZE=str(entries),DELTA_LAG=str(a.lag),DELTA_LIVE=str((['off']+variants).index(a.live)),DELTA_VIEW=str(int(a.stage=='retire')),DELTA_PC=a.pc,SOURCE_MODE=str(a.source))
                    if a.trajectory:env['ROI_ONLY']=str(int(a.roi_only))
                    if a.stream:
                        path=(a.stream/f'{name}.{group}.policy{policy}.bin').resolve()
                        if path.exists():raise FileExistsError(path)
                        env['DBRANCHES']=str(path)
                    if a.events:env['ANCHOR_WATCH']=','.join(a.watch)
                    x=subprocess.run([d/'probe',data],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                    if x.returncode:raise RuntimeError((name,group,policy,x.returncode,x.stdout[-2300:]))
                    if a.events:
                        f=a.events/f'{name}.{group}.policy{policy}.lag{a.lag}.gz'
                        with gzip.open(f,'xt') as out:
                            for line in x.stdout.splitlines():
                                if line.startswith('AOBS '):out.write(line[5:]+'\n')
                    rows=[dict(zip(fields,map(int,line.split()[1:]),strict=True)) for line in x.stdout.splitlines() if line.startswith('BDELT ')]
                    extra,=[dict(zip(other,map(int,line.split()[1:]),strict=True)) for line in x.stdout.splitlines() if line.startswith('DBASE ')]
                    check(len(rows)>=2 and rows[0]['pc']==0 and rows[1]['pc']==0 and extra['mismatch_operands']==0,group)
                    for y in rows:
                        y['pc']=hex(y['pc']);y['stage']=['exec','retire'][y['stage']]
                        if a.live=='off':check(y['base_errors']==y['issued_errors'],y)
                        if a.live!='off' and y['stage']==a.stage and int(a.pc,0)==0:
                            check(y['base_errors']-y[a.live+'_saved']+y[a.live+'_lost']==y['issued_errors'],y)
                        writer.writerow(dict(profile=name,trace=group,policy=policy,input_sha256=h,stock=int(a.stock),entries=entries,lag=a.lag,live=a.live,view=a.stage,target=a.pc,source=a.source,**extra,**y))
                        if y['pc'] in ('0x0','0xffffdfdf0814','0xfffff21fcc78'):
                            print(name,group,policy,entries,y['pc'],y['stage'],y['branches'],y['base_errors'],y['issued_errors'],y['pre_idiom_errors'],y['flags2'],*[y[k+'_saved']-y[k+'_lost'] for k in variants],file=sys.stderr,flush=True)
                    sys.stdout.flush()
if __name__=='__main__':main()
