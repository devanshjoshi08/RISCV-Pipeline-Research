"""Cross schedule and passive feature policy, with simultaneous matched-state erasures."""
import csv,hashlib,tempfile,subprocess,sys,os,argparse,shutil
from pathlib import Path
from cbp_probe import source_root, HERE,check,replace_one as sub
from prefix_probe import make
from crack_probe import patch_reader
keys='pc actual data one two at_decode at_first at_done resolved_hint ghr'.split()
cols=['pc_address','branches','errors']+[k+'_'+s for k in keys for s in ['saved','lost']]+['mask_'+k+'_'+s for k in ['decode','first','done'] for s in ['data_right','mask_right']]
def build(src,d,stock):
    shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.o','*.a','*.log','*.bin','test','.git','sample_traces'))
    if stock:make(['git','apply','--whitespace=nowarn','-R',HERE/'cbp_baseline.diff'],d)
    lib=d/'lib';shutil.copy(HERE/'feature_probe.h',lib)
    p=lib/'trace_reader.h';patch_reader(p);s=p.read_text()
    s=sub(s,'        uint8_t base_upd_pos_in_out_regs = UINT8_MAX;', '        int audit_lanes=0,audit_hi=0;\n        uint8_t base_upd_pos_in_out_regs = UINT8_MAX;')
    s=sub(s,'                    if(audit_policy ? audit_split() : val != 0)','''                    ++audit_lanes;
                    audit_hi+=val!=0;
                    if(audit_policy ? audit_split() : val != 0)''')
    s=sub(s,'        nInstr++;','''        nInstr++;
        bool audit_full=!is_load(mInstr.mType)||mInstr.mMemSize>=16*(mInstr.mNumOutRegs-int(base_update_present));
        fprobe::enqueue_macro(nInstr,mInstr.mPc,mTotalPieces,mInstr.mNumOutRegs,audit_lanes,audit_hi,audit_full,audit_policy);''')
    p.write_text('#include "feature_probe.h"\n'+s)
    p=lib/'uarchsim.cc';s=p.read_text()
    if not stock:
        i=s.index('   {\n#ifdef NDEBUG\n#error Keep assertions enabled')
        j=s.index('   if(is_branch)\n',i)
        s=s[:i]+s[j:]
    s=s.replace('activity_trace<<','if(LOG_LEVEL)activity_trace<<')
    for fn,code in [
     ('notify_instr_fetch','fprobe::fetch(seq_no,piece,inst->pc,fetch_cycle);'),
     ('notify_instr_decode','fprobe::decode(window_entry.seq_no,current_cycle);'),
     ('notify_instr_execute_resolve','fprobe::execute(window_entry.seq_no,current_cycle,is_cond_br(window_entry.exec_info.dec_info.insn_class),window_entry.exec_info.taken.value_or(false));')]:
        s=sub(s,fn+'(',code+'\n            '+fn+'(')
    p.write_text('#include "feature_probe.h"\n'+s)
    p=lib/'bp.cc';p.write_text('#include "feature_probe.h"\n'+sub(p.read_text(),'      misp = (pred_taken != taken);','      fprobe::observe(seq_no,pc,pred_cycle,pred_taken,taken);\n      misp = (pred_taken != taken);'))
    p=lib/'cbp.cc';p.write_text('#include "feature_probe.h"\n'+sub(p.read_text(),'  endCondDirPredictor();','  fprobe::report();\n  endCondDirPredictor();'))
    make(['make','-C','lib','-j1'],d)
    make([os.getenv('CXX','c++'),'-O3','-std=c++17','cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o','probe'],d)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root()/'large')
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch/traces/cbp')
    p.add_argument('--windows',nargs='+',default=['compress_0_0','compress_2_0','web_2_0','media_1_0','fp_2_0','infra_2_0','fp_2_1','compress_0_1','fp_0_0','fp_1_0','int_0_0'])
    p.add_argument('--policies',nargs='+',type=int,choices=[0,1,2],default=[0,2])
    p.add_argument('--stock',action='store_true')
    a=p.parse_args()
    writer=csv.DictWriter(sys.stdout,fieldnames=['trace','policy','input_sha256','stock']+cols,lineterminator='\n');writer.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        d=Path(t)/'engine';build(a.src,d,a.stock)
        for group in a.windows:
            data=(a.root/(group+'.gz')).resolve()
            h=hashlib.sha256(data.read_bytes()).hexdigest()
            for policy in a.policies:
                x=subprocess.run([d/'probe',data],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=dict(os.environ,CRACK=str(policy)))
                if x.returncode:raise RuntimeError((group,policy,x.returncode,x.stdout[-2300:]))
                rows=[]
                for line in x.stdout.splitlines():
                    if not line.startswith('FPROBE '):continue
                    y=dict(zip(cols,map(int,line.split()[1:]),strict=True));rows.append(y)
                check(rows and rows[0]['pc_address']==0,group)
                for y in sorted(rows,key=lambda r:r['pc_address']):
                    y['pc_address']=hex(y['pc_address'])
                    writer.writerow(dict(trace=group,policy=policy,input_sha256=h,stock=int(a.stock),**y))
                sys.stdout.flush();y=rows[0]
                print(group,policy,y['errors'],*[y[k+'_saved']-y[k+'_lost'] for k in keys],*[y['mask_'+k+'_data_right']-y['mask_'+k+'_mask_right'] for k in ('decode','first','done')],file=sys.stderr,flush=True)
if __name__=='__main__':main()
