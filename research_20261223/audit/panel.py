"""Native source panel specified in PANEL.md. Execute in audit/."""
import csv,hashlib,os,shutil,struct,subprocess,sys,tempfile
from pathlib import Path
from cbp_probe import source_root,HERE,check,replace_one as sub
from crack_probe import patch_reader
from prefix_probe import make,overlay
PROFILES=['pip','runlts']
DOMAINS='compress int fp infra media web'.split()
THRESHOLD=700000
FIELDS='profile trace input_sha256 arch_sha256 archive_sha256 control_stream treatment_stream trigger_ordinal trigger_pc roi_fetch branches base_errors trial_errors base_cycles trial_cycles error_delta cycle_delta changed added repaired same_pc first_after last_after longest_unchanged_tail'.split()
def libbuild(src,d,extension=None):
    shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.o','*.a','*.log','*.bin','test','.git','sample_traces'))
    make(['git','apply','--whitespace=nowarn','-R',HERE/'cbp_baseline.diff'],d)
    lib=d/'lib';shutil.copy(HERE/'panel_hooks.h',lib)
    patch_reader(lib/'trace_reader.h')
    p=lib/'uarchsim.cc';s=p.read_text().replace('activity_trace<<','if(LOG_LEVEL)activity_trace<<')
    s=sub(s,'   notify_instr_fetch(','   panel::fetched(piece,fetch_cycle);\n   notify_instr_fetch(')
    key='   if(is_branch)\n   {\n       bool predicted_taken = false;'
    s=sub(s,key,'''   if(is_cond_br(inst->insn_class)){
       if(panel::delay())fetch_cycle++;
       panel::record(inst->pc,predict_cycle,exec_cycle,_current_execute_info.taken.value(),br_mispred);
   }
'''+key)
    key='   BP.output_periodic_info(num_insts_per_epoch, num_cycles_per_epoch);'
    s=sub(s,key,'   panel::report(cycle);\n'+key)
    if extension:s=extension(lib,s)
    p.write_text('#include "panel_hooks.h"\n'+s)
    make(['make','-C','lib','-j1'],d)
def native(lib,name,d,extension=None):
    shutil.copytree(lib,d);overlay(name,d,HERE/'.cbp_external')
    if extension:extension(name,d)
    files=['cond_branch_predictor_interface.cc']
    if name=='runlts':files+=['my_cond_branch_predictor.cc']
    if name=='pip':files+=sorted((d/'idioms').glob('[a-z]*.cc'))
    make([os.getenv('CXX','c++'),'-O3','-std=c++17','-I.','-w','-DNDEBUG','-include','algorithm','-include','vector','-include','cassert',*files,'lib/libcbp.a','-lz','-o','probe'],d)
def run(d,trace,threshold):
    env=dict(os.environ,CRACK='2',TARGET_ORDINAL=str(threshold))
    result=subprocess.run([d/'probe',trace],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
    check(result.returncode==0,(trace,threshold,result.stdout[-1200:]))
    info,=[list(map(int,line.split()[1:]))for line in result.stdout.splitlines()if line.startswith('PANEL ')]
    return (d/'panel.bin').read_bytes(),info
def measure(d,trace):
    base,(start,end,untouched)=run(d,trace,0)
    trial,(start2,end2,trigger)=run(d,trace,THRESHOLD)
    check(not untouched and start==start2 and trigger>=THRESHOLD,(start,start2,untouched,trigger))
    arch=hashlib.sha256();old=pc0=first=first_after=last_after=0
    n=err0=err1=added=repaired=same=0
    for x,y in zip(struct.iter_unpack('<QIIII',base),struct.iter_unpack('<QIIII',trial),strict=True):
        pc,f,e,m,b=x;pt,ft,et,mt,bt=y
        if (pc,m,b&1)!=(pt,mt,bt&1) or not old<m or (m<=trigger and x!=y):raise ValueError((trace,x,y))
        old=m;arch.update(struct.pack('<QIB',pc,m,b&1))
        if not first and m>=THRESHOLD:first=m;pc0=pc
        if m<=400000:continue
        n+=1;err0+=b in(1,2);err1+=bt in(1,2)
        if b==bt:continue
        if not first_after:first_after=m-trigger
        last_after=m-trigger;same+=pc0==pc
        if bt in(1,2):added+=1
        else:repaired+=1
    check(first==trigger and err1-err0==added-repaired,(trace,first,trigger))
    return dict(arch_sha256=arch.hexdigest(),control_stream=hashlib.sha256(base).hexdigest(),treatment_stream=hashlib.sha256(trial).hexdigest(),
                trigger_ordinal=trigger,trigger_pc=hex(pc0),roi_fetch=start,branches=n,base_errors=err0,trial_errors=err1,
                base_cycles=end-start,trial_cycles=end2-start2,error_delta=err1-err0,cycle_delta=end2-end,changed=added+repaired,
                added=added,repaired=repaired,same_pc=same,first_after=first_after,last_after=last_after,longest_unchanged_tail=2400000-trigger-last_after)
def prereg():
    p=HERE/'PANEL.md';sha=(HERE/'panel_preregistered.sha256').read_text().split()[0]
    check(hashlib.sha256(p.read_bytes()).hexdigest()==sha,'protocol mismatch')
    out={}
    for line in p.read_text().splitlines():
        if not line.endswith('.gz'):continue
        digest,ref=line.split()
        t=(HERE/ref).resolve()
        check(hashlib.sha256(t.read_bytes()).hexdigest()==digest,(ref,'unexpected input'))
        out[t.stem]=(t,digest)
    check(list(out)==[k+'_0_2'for k in DOMAINS],'unexpected panel')
    return out
if __name__=='__main__':
    a=prereg()
    codes={r['label']:r['sha256']for r in csv.DictReader(open(HERE/'cbp_archives.csv'))}
    output=csv.DictWriter(sys.stdout,fieldnames=FIELDS,lineterminator='\n');output.writeheader()
    fingerprints={}
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        t=Path(t);lib=t/'base';libbuild(source_root()/'large',lib)
        for name in PROFILES:
            d=t/name;native(lib,name,d)
            for group,(path,digest) in a.items():
                result=measure(d,path)
                fingerprints.setdefault(group,result['arch_sha256'])
                check(fingerprints[group]==result['arch_sha256'],(name,group,'architectural mismatch'))
                output.writerow(dict(profile=name,trace=group,input_sha256=digest,archive_sha256=codes[name],**result));sys.stdout.flush()
                print(name,group,*[result[k]for k in ['base_errors','trial_errors','base_cycles','trial_cycles','changed']],file=sys.stderr,flush=True)
