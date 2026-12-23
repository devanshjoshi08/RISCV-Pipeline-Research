"""Causal delay/pressure and single-site oracle sensitivity on a copied CBP engine."""
import argparse,csv,hashlib,os,shutil,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def source_root():
    return HERE/'cbp_sources' if (HERE/'cbp_sources/large').is_dir() else Path('/tmp/tc-slices.EDxG2BWK/m2')
def window_path(args,group):
    prefix,kind=group.split('_')
    ext={'a':'0_0','b':'0_1','c':'1_0'}[prefix]
    local=HERE.parent/'scratch/traces/cbp'/(kind+'_'+ext+'.gz')
    provided=getattr(args,prefix)
    return ((provided/(kind+'.gz')) if provided else local).resolve()
COLS=('instructions cycles roi_start_fetch roi_cycles checkpoint_stall peak_unresolved cond misses charge step_extension '
      'loads load_gt216 excess_cycles target_T target_N target_lat_T target_lat_N target_miss target_charge '
      'target_step_extension target_miss_lat target_max_lat target_p50_lat target_p95_lat target_peak_unresolved '
      'chain_loads chain_latency216').split()
def check(ok,msg):
    if not ok:raise ValueError(msg)
def replace_one(s,key,new):
    check(s.count(key)==1,(key,s.count(key)))
    return s.replace(key,new)
def build(src,dest,crack=False,customize=None):
    shutil.copytree(src,dest,ignore=shutil.ignore_patterns('*.o','*.a','*.log','*.bin','test','.git'))
    lib=dest/'lib'
    shutil.copy(HERE/'cbp_probe.h',lib)
    head=lib/'uarchsim.cc'
    s=head.read_text()
    s=replace_one(s,'#include "parameters.h"','#include "parameters.h"\n#include "cbp_probe.h"')
    s=replace_one(s,'   assert(previous_fetch_cycle <= fetch_cycle);','''   {
       auto before=fetch_cycle;
       window_audit::reserve(fetch_cycle,is_cond_br(inst->insn_class));
       if(before!=fetch_cycle){num_fetched=0;num_fetched_branch=0;}
   }
   assert(previous_fetch_cycle <= fetch_cycle);''')
    s=replace_one(s,'   bool br_mispred = false;','   const uint64_t no_miss_fetch=fetch_cycle;\n   bool br_mispred = false;')
    begin=s.index('   {\n#ifdef NDEBUG\n#error Keep assertions enabled')
    end=s.index('   if(is_branch)\n',begin)
    log = ''
    if crack:
        from crack_probe import patch_reader
        patch_reader(lib/'trace_reader.h')
        log='   if (std::getenv("RECORD_TIMING"))\n'+s[begin:end]
    s=s[:begin]+log+'''   window_audit::sample(inst->pc,predict_cycle,exec_cycle,no_miss_fetch,fetch_cycle,observed_issue,
      is_cond_br(inst->insn_class),inst->is_load,inst->is_taken,br_mispred,inst->is_last_piece);
'''+s[end:]
    s=replace_one(s,'   BP.output_periodic_info(num_insts_per_epoch, num_cycles_per_epoch);','   window_audit::report(cycle);\n   BP.output_periodic_info(num_insts_per_epoch, num_cycles_per_epoch);')
    head.write_text(s)
    bp=lib/'bp.cc'
    s=bp.read_text()
    s=replace_one(s,'      misp = (pred_taken != taken);','''      static const uint64_t oracle_site=std::getenv("TARGET_ORACLE") ? strtoull(std::getenv("TARGET_ORACLE"),nullptr,0):0;
      if(oracle_site && pc==oracle_site)pred_taken=taken;
      misp = (pred_taken != taken);''')
    bp.write_text('#include <cstdlib>\n'+s)
    if customize is not None:customize(dest)
    def cmd(args):
        result=subprocess.run(args,cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if result.returncode:raise RuntimeError(result.stdout[-9000:])
    cmd(['make','-j1','-C','lib'])
    opts=['-DNDEBUG'] if (dest/'idioms').exists() else []
    cmd(['c++','-O3','-std=c++17',*opts,'cond_branch_predictor_interface.cc',*sorted((dest/'idioms').glob('[a-z]*.cc')),'lib/libcbp.a','-lz','-o','probe'])
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--src',type=Path,default=source_root()/'pip')
    for prefix in ('a','b','c'):p.add_argument('--'+prefix,type=Path)
    p.add_argument('--groups',nargs='+',default=['a_web'])
    p.add_argument('--site',default='0xaaaaab345230')
    p.add_argument('--short',action='store_true')
    p.add_argument('--nonoracle',action='store_true')
    a=p.parse_args()
    if not a.src.is_dir():raise RuntimeError('Need fixed CBP source with timing instrumentation')
    with tempfile.TemporaryDirectory(dir=HERE) as work:
        dest=Path(work)/'engine'
        build(a.src,dest)
        cases=[(1024,0,False,False),(256,0,False,False),(256,32,True,False),(256,64,True,False),(256,32,True,True)]
        if a.short:cases=cases[:1]+cases[2:3]
        w=csv.writer(sys.stdout,lineterminator='\n')
        w.writerow(['group','input_sha256','rob','checkpoints','narrow','perfect_cache','site','oracle']+COLS)
        for group in a.groups:
            data=window_path(a,group)
            h=hashlib.sha256(data.read_bytes()).hexdigest()
            for rob,cap,narrow,dc in cases:
                options=['-w',str(rob)]
                if narrow:options+=['-F','8,2,1,1,1','-A','6','-M','3']
                if dc:options+=['-d']
                for oracle in ([0] if a.nonoracle else [0,1]):
                    env=dict(os.environ,TARGET=a.site,CHECKPOINTS=str(cap),TARGET_ORACLE=a.site if oracle else '0')
                    cmd=[dest/'probe',*options,data]
                    run=subprocess.run(cmd,cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                    if run.returncode:raise RuntimeError(run.stdout[-2000:])
                    results,=[list(map(int,line.split()[1:])) for line in run.stdout.splitlines() if line.startswith('WINDOW_AUDIT ')]
                    check(len(results)==len(COLS),(len(results),len(COLS)))
                    check(not cap or results[5]<=cap,('unresolved',results))
                    w.writerow([group,h,rob,cap,int(narrow),int(dc),a.site,oracle,*results])
                    sys.stdout.flush()
                    print(group,rob,cap,dc,oracle,results[1],results[17:20],file=sys.stderr,flush=True)
if __name__=='__main__':main()
