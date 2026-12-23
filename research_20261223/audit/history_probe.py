"""Measure bounded history corrections on re-scheduled CBP streams.

First 400k architectural instructions warm up, following 2M are measured. Set
--live K only to replay a selected correction in the engine. By default all
correctors are passive and train on their own baseline's resolution events.
"""
from pathlib import Path
import argparse, csv, hashlib, os, shutil, subprocess, sys, tempfile
from cbp_probe import COLS, HERE, build, check, replace_one, source_root
KEYS='pc ghr macro_pc uop_pc piece delayed_piece piece_ghr'.split()
AUX='macro uops events base_errors imli255 imli_resets hot_n hot_base_errors'.split()+[tag+k+'_'+sign for tag in ('','hot_') for k in KEYS for sign in ('right','wrong')]
def customize(dest):
    lib=dest/'lib'
    path=lib/'uarchsim.cc'
    s=path.read_text()
    check(s.count('activity_trace<<')==4,'activity log shape')
    s=s.replace('activity_trace<<','if(LOG_LEVEL)activity_trace<<')
    path.write_text(s)
    shutil.copy(HERE/'history_probe.h',dest)
    path=dest/'cond_branch_predictor_interface.cc'
    s=path.read_text()
    s=replace_one(s,'#include <cassert>','#include <cassert>\n#include "history_probe.h"')
    def hook(key,add):
        nonlocal s
        from re import subn
        s,n=subn(r'(\nvoid '+key+r'\s*\([^\n]*\)\s*\{)',r'\1\n    '+add,s)
        check(n==1,('function',key,n))
    hook('notify_instr_fetch','ht::fetch(seq_no,piece,pc,fetch_cycle);')
    hook('notify_instr_decode','ht::decode(decode_cycle,piece);')
    hook('notify_instr_execute_resolve','if(is_cond_br(_exec_info.dec_info.insn_class))ht::resolved(seq_no,pc,execute_cycle,_exec_info.taken.value(),_exec_info.next_pc);')
    hook('endCondDirPredictor','ht::report();')
    if 'const auto idiot_pred = idiot.predict_branch' in s:
        s=replace_one(s,'        return idiot_pred.value();','        return ht::lookup(seq_no,pc,idiot_pred.value());')
    s=replace_one(s,'    return my_prediction;','    return ht::lookup(seq_no,pc,my_prediction);')
    s=replace_one(s,'        cbp2016_tage_sc_l.history_update(seq_no, piece, pc, br_type,','''        bool audit_reset=ht::target(seq_no,resolve_dir,cbp2016_tage_sc_l.active_hist.IMLIcount);
        cbp2016_tage_sc_l.history_update(seq_no, piece, pc, br_type,''')
    lines=s.splitlines()
    for j,line in enumerate(lines):
        if 'cbp2016_tage_sc_l.history_update(seq_no' in line:
            check(line.endswith('next_pc);'),line)
            lines[j]=line[:-len('next_pc);')]+'(audit_reset?pc-1:next_pc));'
    path.write_text('\n'.join(lines)+'\n')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root())
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch/traces/cbp')
    p.add_argument('--profiles',nargs='+',default=['large'])
    p.add_argument('--windows',nargs='+',default=['compress_0_0','fp_0_0','int_0_0','media_0_0','infra_0_0','web_0_0'])
    p.add_argument('--configs',nargs='+',default=['0n','2n','2f','0f'],help='0/1/2 = decoder, f=hint repair n=native')
    p.add_argument('--live',type=int,default=0,choices=range(len(KEYS)+1))
    a=p.parse_args()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['profile','trace','input_sha256','config','live']+COLS+AUX)
    with tempfile.TemporaryDirectory(dir=HERE) as work:
        for profile in a.profiles:
            dest=Path(work)/profile
            build(a.src/profile,dest,crack=True,customize=customize)
            for group in a.windows:
                data=a.root/(group+'.gz')
                h=hashlib.sha256(data.read_bytes()).hexdigest()
                for combo in a.configs:
                    check(combo[0] in '012' and combo[1] in 'nf',combo)
                    env=dict(os.environ,TARGET='0xffffdfdf08b8',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK=combo[0],FIX_IMLI=str(int(combo[1]=='f')),LIVE=str(a.live))
                    env.pop('RECORD_TIMING',None)
                    run=subprocess.run([dest/'probe',data],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                    if run.returncode:raise RuntimeError((profile,group,combo,run.returncode,run.stdout[-2500:]))
                    def parse(key,columns):
                        rr,=[list(map(int,line.split()[1:])) for line in run.stdout.splitlines() if line.startswith(key+' ')]
                        check(len(rr)==len(columns),(len(rr),len(columns)))
                        return rr
                    t=parse('WINDOW_AUDIT',COLS); m=parse('HIST_AUDIT',AUX)
                    check(t[0]==m[0]==2400000 and t[6]==m[2] and t[13]+t[14]==m[6],('inconsistent',t,m))
                    if not a.live:check(t[7]==m[3] and t[17]==m[7],'prediction mismatch')
                    if a.live:check(t[7]==m[3]-m[8+(a.live-1)*2]+m[9+(a.live-1)*2],'live mismatch')
                    w.writerow([profile,group,h,combo,a.live,*t,*m]);sys.stdout.flush()
                    print(profile,group,combo,t[3],t[7],m[4],m[5],*[m[i]-m[i+1] for i in range(8,22,2)],file=sys.stderr,flush=True)
if __name__=='__main__':main()
