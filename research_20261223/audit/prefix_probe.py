"""Paired high-lane counterfactuals with stock predictor source in a copied build.

Imports public zip files by exact digest from --archives, then overlays C++ source
files only. The simulator runs original and altered prefix strictly serially.
The child cannot read any data back into the parent prediction path.
"""
import argparse,csv,hashlib,os,sys,tempfile,shutil,subprocess,zipfile
from pathlib import Path
from cbp_probe import HERE,replace_one as sub,check,source_root
from crack_probe import patch_reader
def make(cmd,d):
    p=subprocess.run(cmd,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if p.returncode:raise RuntimeError(p.stdout[-4400:])
def lib_build(src,d,stock):
    shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.o','*.a','*.log','*.bin','test','.git','sample_traces'))
    if stock:make(['git','apply','--whitespace=nowarn','-R',HERE/'cbp_baseline.diff'],d)
    lib=d/'lib';shutil.copy(HERE/'prefix_probe.h',lib)
    p=lib/'trace_reader.h';patch_reader(p);s=p.read_text()
    s=sub(s,'gz::igzstream * dpressed_input;','std::istringstream * dpressed_input;')
    s=sub(s,'''        dpressed_input = new gz::igzstream();
        dpressed_input->open(trace_name, std::ios_base::in | std::ios_base::binary);''','''        gz::igzstream original(trace_name);
        std::ostringstream unpack;
        unpack<<original.rdbuf();
        if(unpack.str().empty())std::abort();
        dpressed_input = new std::istringstream(unpack.str(),std::ios_base::in|std::ios_base::binary);''')
    s=sub(s,'''                    mInstr.mOutRegsValues.push_back(val);
                    if(audit_policy ? audit_split() : val != 0)''','''                    if(mInstr.mNumOutRegs==1 && (!is_load(mInstr.mType) || mInstr.mMemSize==16))
                        prefixcheck::intervene(nInstr+1,mInstr.mPc,is_load(mInstr.mType),val);
                    mInstr.mOutRegsValues.push_back(val);
                    if(audit_policy ? audit_split() : val != 0)''')
    p.write_text('#include "prefix_probe.h"\n'+s)
    p=lib/'uarchsim.cc';s=p.read_text()
    if not stock:
        i=s.index('   {\n#ifdef NDEBUG\n#error Keep assertions enabled')
        j=s.index('   if(is_branch)\n',i)
        s=s[:i]+s[j:]
    s=s.replace('activity_trace<<','if(LOG_LEVEL)activity_trace<<')
    for i,key in enumerate(['notify_instr_fetch','notify_instr_decode','notify_agen_complete','notify_instr_execute_resolve','notify_instr_commit']):
        msg='prefixcheck::hook('+str(i)+','
        if i==0:msg+='seq_no,piece,inst->pc,fetch_cycle);'
        elif i==4:msg+='w.seq_no,w.piece,w.PC,current_cycle);'
        else:msg+='window_entry.seq_no,window_entry.piece,window_entry.PC,current_cycle);'
        s=sub(s,key+'(',msg+'\n            '+key+'(')
    p.write_text('#include "prefix_probe.h"\n'+s)
    p=lib/'bp.cc';p.write_text('#include "prefix_probe.h"\n'+sub(p.read_text(),'      misp = (pred_taken != taken);','      prefixcheck::observe(seq_no,pc,pred_cycle,pred_taken,taken);\n      misp = (pred_taken != taken);'))
    p=lib/'cbp.cc';p.write_text('#include "prefix_probe.h"\n'+sub(p.read_text(),'  endCondDirPredictor();','  prefixcheck::report();\n  endCondDirPredictor();'))
    make(['make','-C','lib','-j1'],d)
def overlay(name,d,archives):
    if name in ('large','piece'):return
    row,=[r for r in csv.DictReader((HERE/'cbp_archives.csv').open()) if r['label']==name]
    path=archives/row['name']
    check(hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],path)
    with zipfile.ZipFile(path) as z:
        for key in z.namelist():
            if not key.endswith(('.h','.cc','.cpp','.hh')):continue
            out=d/key
            check(out.resolve().is_relative_to(d.resolve()),out)
            out.parent.mkdir(exist_ok=True,parents=True);out.write_bytes(z.read(key))
def instrument(name,d):
    if name=='piece':
        shutil.copy(HERE/'history_probe.h',d)
        p=d/'cond_branch_predictor_interface.cc';s=p.read_text()
        def attach(fn,code):
            nonlocal s
            import re
            s,n=re.subn(r'(\nvoid '+fn+r'\s*\([^\n]*\)\s*\{)',r'\1\n    '+code,s)
            check(n==1,fn)
        attach('notify_instr_fetch','ht::fetch(seq_no,piece,pc,fetch_cycle);')
        attach('notify_instr_decode','ht::decode(decode_cycle,piece);')
        attach('notify_instr_execute_resolve','if(is_cond_br(_exec_info.dec_info.insn_class))ht::resolved(seq_no,pc,execute_cycle,_exec_info.taken.value(),_exec_info.next_pc);')
        s=sub(s,'    return my_prediction;','''    auto ans=ht::lookup(seq_no,pc,my_prediction);
    prefixcheck::token=ans;
    prefixcheck::chosen=true;
    return ans;''')
        s=sub(s,'        cbp2016_tage_sc_l.history_update(seq_no,','''        ht::target(seq_no,resolve_dir,cbp2016_tage_sc_l.active_hist.IMLIcount);
        cbp2016_tage_sc_l.history_update(seq_no,''')
        p.write_text('#include "lib/prefix_probe.h"\n#include <iostream>\n#include "history_probe.h"\n'+s)
    elif name=='ball':
        p=d/'my_cond_branch_predictor.h';s=p.read_text()
        s=sub(s,'            load_pred_time_hist_t load_pred_time_hist = {};','''            if(prefixcheck::running && piece>0 && prefixcheck::macro==prefixcheck::start && load_pattern_table_lookup_hit)prefixcheck::me().mask++;
            load_pred_time_hist_t load_pred_time_hist = {};''')
        s=sub(s,'            ball_pred_time_histories.emplace(seq_no, ball_pred_time_hist);','''            prefixcheck::token=(uint64_t(ball_predict_valid)<<1)|uint64_t(ball_predict);
            prefixcheck::chosen=use_ball_predict;
            ball_pred_time_histories.emplace(seq_no, ball_pred_time_hist);''')
        p.write_text('#include "lib/prefix_probe.h"\n'+s)
    elif name=='pip':
        p=d/'idioms/idiom_tracker.cc';s=p.read_text()
        s=sub(s,'            track.notify_fetch(id, pc);','''            if(prefixcheck::running && pc.second>0 && prefixcheck::macro==prefixcheck::start)prefixcheck::me().mask++;
            track.notify_fetch(id, pc);''')
        p.write_text('#include "../lib/prefix_probe.h"\n'+s)
        p=d/'cond_branch_predictor_interface.cc';s=p.read_text()
        s=sub(s,'    if (idiot_pred.has_value())','''    prefixcheck::token=idiot_pred.has_value()?1+int(idiot_pred.value()):0;
    prefixcheck::chosen=idiot_pred.has_value();
    if (idiot_pred.has_value())''')
        p.write_text('#include "lib/prefix_probe.h"\n'+s)
    elif name=='csc':
        p=d/'cond_branch_predictor_interface.cc';s=p.read_text()
        s=sub(s,'    const bool cold_sc_pred =','''    for(auto k:knobs)prefixcheck::token=prefixcheck::digest(prefixcheck::token^k);
    const bool cold_sc_pred =''')
        s=sub(s,'        my_prediction = cold_sc_pred;', '        prefixcheck::chosen=true;\n        my_prediction = cold_sc_pred;')
        p.write_text('#include "lib/prefix_probe.h"\n'+s)
    elif name=='runlts':
        p=d/'my_cond_branch_predictor.cc';s=p.read_text()
        s=sub(s,'        pred_time_histories.emplace(get_unique_inst_id(seq_no, piece), active_hist);','''        if(prefixcheck::running){
            for(auto x : active_hist.register_values)prefixcheck::token=prefixcheck::digest(prefixcheck::token^x);
        }
        pred_time_histories.emplace(get_unique_inst_id(seq_no, piece), active_hist);''')
        s=sub(s,'        pred_time_histories.at(get_unique_inst_id(seq_no, piece)).perceptron_sum_at_prediction = pv.LSUM;','''        if(prefixcheck::running){
           auto &side=prefixcheck::me().mask;side=0;
           for(auto i:active_hist.best_reg){
             side=prefixcheck::digest(side^uint64_t(i+1));
             if(i>=0)side=prefixcheck::digest(side^active_hist.register_values.at(i));
           }
           int q=pv.chooser();
           prefixcheck::chosen=q==3||(q==1&&FirstH<0)||(q==2&&SecondH<0);
        }
        pred_time_histories.at(get_unique_inst_id(seq_no, piece)).perceptron_sum_at_prediction = pv.LSUM;''')
        p.write_text('#include "lib/prefix_probe.h"\n'+s)
def build(name,lib,d,a):
    shutil.copytree(lib,d)
    overlay(name,d,a.archives)
    if not a.bare:instrument(name,d)
    files=['cond_branch_predictor_interface.cc']
    if name in ('runlts','lvcp'):files+=['my_cond_branch_predictor.cc']
    if name=='pip':files+=sorted((d/'idioms').glob('[a-z]*.cc'))
    make([os.getenv('CXX','c++'),'-O3','-std=c++17','-I.','-w','-DNDEBUG','-include','algorithm','-include','vector','-include','cassert',*files,'lib/libcbp.a','-lz','-o','probe'],d)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root()/'large')
    p.add_argument('--archives',type=Path,default=HERE/'.cbp_external')
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch/traces/cbp')
    p.add_argument('--profiles',nargs='+',default=['large','pip','runlts','csc','ball'])
    p.add_argument('--windows',nargs='+',default=['compress_0_0'])
    p.add_argument('--policies',nargs='+',type=int,choices=[0,2],default=[0,2])
    p.add_argument('--quota',type=int,default=256)
    p.add_argument('--stride',type=int,default=31)
    p.add_argument('--seed',type=int,default=2341)
    p.add_argument('--bins',type=int,default=0)
    p.add_argument('--bare',action='store_true')
    p.add_argument('--stock',action='store_true')
    p.add_argument('--detail',action='store_true')
    p.add_argument('--differences',type=Path)
    a=p.parse_args();writer=None
    fout=a.differences.open('w') if a.differences else None
    if fout:
        diff=csv.writer(fout,lineterminator='\n')
        diff.writerow('profile trace policy source_ordinal branch_ordinal source_pc branch_pc nonzero native alternate actual same_schedule before_decode feature_changed native_selected alt_selected extra_match'.split())
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        lib=Path(temp)/'engine';lib_build(a.src,lib,a.stock)
        for name in a.profiles:
            print('building',name,file=sys.stderr,flush=True)
            dest=Path(temp)/name;build(name,lib,dest,a)
            for group in a.windows:
                data=(a.root/(group+'.gz')).resolve()
                h=hashlib.sha256(data.read_bytes()).hexdigest()
                for policy in a.policies:
                    env=dict(os.environ,BINS=str(a.bins),FIX_IMLI='0',LIVE='5' if name=='piece' else '0',CRACK=str(policy),QUOTA=str(a.quota),STRIDE=str(a.stride),SEED=str(a.seed),DETAIL=str(int(a.detail)))
                    run=subprocess.run([dest/'probe',data],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                    if run.returncode:raise RuntimeError((name,group,policy,run.returncode,run.stdout[-1500:]))
                    marks=[line.split()[1:] for line in run.stdout.splitlines() if line.startswith('PREFIX ')]
                    check(len(marks)==1,(name,group,policy,run.stdout[-1800:]))
                    v=dict(profile=name,trace=group,bins=a.bins,policy=policy,input_sha256=h,stock=int(a.stock),bare=int(a.bare),seed=a.seed,stride=a.stride,quota=a.quota)
                    v.update({k:int(val) for k,val in (t.split('=') for t in marks[0])})
                    if writer is None:
                        writer=csv.DictWriter(sys.stdout,fieldnames=list(v),lineterminator='\n')
                        writer.writeheader()
                    differences=[line.split()[1:] for line in run.stdout.splitlines() if line.startswith('DIFF ')]
                    check(sum(parts[5]!=parts[6] for parts in differences)==v['flip'],('incomplete differences',v))
                    writer.writerow(v);sys.stdout.flush()
                    if fout:
                        for parts in differences:diff.writerow([name,group,policy,*parts])
                        fout.flush()
                    print(name,group,policy,*[v[k] for k in 'errors eligible trial pairs same flip flip_same feature_diff chosen_diff side_diff'.split()],file=sys.stderr,flush=True)
if __name__=='__main__':main()
