"""Matched one-time branch and timing interventions, with no outcome-based trigger."""
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,os,struct,subprocess,sys,tempfile
from delta_probe import build_lib,compile_bp,source_root,HERE,sub,check
from rank_compare import collect
MODES=['noop','invert','bubble','delay','reset']
FIELDS=('profile trace mode threshold pc macro fetch execute orig_pred orig_actual direct_added baseline_errors trial_errors '
        'downstream_net extra repaired changed_same_pc changed_other_pc pcs_changed first_changed_after last_changed_after '
        'unchanged_tail max_quiet_between first_duration_change last_duration_change changed_duration '
        'shift_tail last_shift min_shift max_shift cycle_delta baseline_cycles warm_fingerprint stream_hash').split()
BINS=[100,1000,10000,100000,1000000,2400000]
FIELDS += [f'{kind}_{n}' for kind in ['flip','long'] for n in BINS]
def inject(p,s):
    source=p.read_text()
    source=sub(source,'inline bool predict(U seq,U pc,bool base){','''inline U threshold=opt("THRESHOLD"),action=opt("ACTION"),acted=0;
inline bool bubble=false;
inline bool predict(U seq,U pc,bool base){''')
    source=sub(source,' if((!roi_only||macro>400000)&&live>0&&live<=NUM',''' if(action&&q.macro>=threshold&&!acted){
    acted=q.macro;
    if(action==1)return !base;
    if(action>=2)bubble=true;
 }
 if((!roi_only||macro>400000)&&live>0&&live<=NUM''')
    p.write_text(source)
    return sub(s,'   bdp::measure(seq_no, nominal_next_fetch, exec_cycle, br_mispred);','''   bdp::measure(seq_no, nominal_next_fetch, exec_cycle, br_mispred);
   if(bdp::bubble){
       // Add one bubble after the selected conditional instruction.
       bdp::bubble=false;
       if(bdp::action!=3){num_fetched=0;num_fetched_branch=0;}
       if(bdp::action!=4)fetch_cycle++;
   }''')
def bins(delta):
    for n in BINS:
        if delta<=n:return n
    raise ValueError(delta)
def compare(base,test,seed,mode,ref,info,stock=False):
    check(len(base)==len(test),mode)
    q=Counter();q.update({'threshold':seed,'baseline_errors':ref['base_errors'],'baseline_cycles':ref['roi_cycles'],'warm_fingerprint':ref['warm_fingerprint']})
    q['cycle_delta']=info[6]-ref['roi_cycles']
    check((stock or info[2]==0) and info[3]==0 and info[5]==ref['roi_fetch']and info[8]==ref['warm_fingerprint'],info)
    stream_hash=hashlib.sha256(test).hexdigest()
    touched=set();previous=steady=0;last=0;end=2400000
    for x,y in zip(struct.iter_unpack('<QIIII',base),struct.iter_unpack('<QIIII',test),strict=True):
        pc,f,e,n,b=x;pt,ft,et,nt,bt=y
        if n>400000:q['trial_errors']+=bt in (1,2)
        if n<seed or mode=='noop':
            if x!=y:raise ValueError(('pre-existing change',x,y))
            continue
        check((pc,n,b&1)==(pt,nt,bt&1),(x,y))
        if not q['macro']:
            check(f==ft and e==et and ((b!=bt)==(mode=='invert')),(mode,x,y))
            q.update({'macro':n,'pc':pc,'fetch':f,'execute':e,'orig_pred':b>>1,'orig_actual':b&1,
                'direct_added':int(bt in (1,2))-int(b in(1,2))})
            last=n;previous=n;continue
        offset=n-q['macro'];shift=ft-f
        q['min_shift']=min(q['min_shift'],shift);q['max_shift']=max(q['max_shift'],shift)
        if e-f!=et-ft:
            q['changed_duration']+=1;q[f'long_{bins(offset)}']+=1
            if not q['first_duration_change']:q['first_duration_change']=offset
            q['last_duration_change']=offset
        if shift!=steady or et-e!=shift:
            last=n;steady=shift
        if bt!=b:
            touched.add(pc)
            if not q['first_changed_after']:q['first_changed_after']=offset
            if q['last_changed_after']:q['max_quiet_between']=max(q['max_quiet_between'],n-previous)
            q['last_changed_after']=offset;previous=n
            q['changed_same_pc' if pc==q['pc']else 'changed_other_pc']+=1
            q['extra' if bt in (1,2)else 'repaired']+=1;q[f'flip_{bins(offset)}']+=1
    if mode=='noop':
        check(q['cycle_delta']==0 and base==test,(mode,stream_hash))
    else:
        check(q['macro']>=seed,(q,mode));q['unchanged_tail']=end-previous;q['shift_tail']=end-last;q['last_shift']=steady
    q['pcs_changed']=len(touched);q['downstream_net']=q['extra']-q['repaired']
    check(q['trial_errors']-q['baseline_errors']==q['direct_added']+q['downstream_net'],q)
    return dict(q,mode=mode,pc=hex(q['pc']),stream_hash=stream_hash)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root()/'large');p.add_argument('--archives',type=Path,default=HERE/'.cbp_external')
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch/traces/cbp')
    p.add_argument('--streams',type=Path,default=HERE/'pip_streams')
    p.add_argument('--baseline',type=Path,default=HERE/'rank_repeat.csv')
    p.add_argument('--windows',nargs='+',default=['web_0_0','int_0_0'])
    p.add_argument('--seeds',nargs='+',type=int,default=[700000,1600000])
    p.add_argument('--modes',nargs='+',choices=MODES[1:],default=MODES[1:3])
    p.add_argument('--profile',default='pip')
    a=p.parse_args();check(min(a.seeds)>400000 and max(a.seeds)<2400000,'invalid ordinal')
    ref=collect([a.baseline]);writer=csv.DictWriter(sys.stdout,fieldnames=FIELDS,restval=0,lineterminator='\n');writer.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        t=Path(t);lib=t/'base';build_lib(a.src,lib,False,False,True,True,inject)
        d=t/a.profile;compile_bp(lib,a.profile,d,a)
        for trace in a.windows:
            file=(a.root/(trace+'.gz')).resolve()
            row=ref[a.profile,trace,2,2,'0x0']
            check(hashlib.sha256(file.read_bytes()).hexdigest()==row['input_sha256'],trace)
            base=(a.streams/f'{a.profile}.{trace}.policy2.bin').read_bytes()
            dest=t/'test.bin'
            for seed,mode in [(0,'noop')]+[(s,m) for s in a.seeds for m in a.modes]:
                env=dict(os.environ,CRACK='2',DELTA_SIZE='256',DELTA_LAG='2',DELTA_LIVE='0',DELTA_VIEW='0',DELTA_PC='0',SOURCE_MODE='0',DBRANCHES=str(dest),ROI_ONLY='0',THRESHOLD=str(seed),ACTION=str(MODES.index(mode)))
                r=subprocess.run([d/'probe',file],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                check(r.returncode==0,(trace,mode,seed,r.stdout[-1000:]))
                info,=[list(map(int,line.split()[1:])) for line in r.stdout.splitlines() if line.startswith('DBASE ')]
                y=compare(base,dest.read_bytes(),seed,mode,row,info)
                writer.writerow(dict(y,profile=a.profile,trace=trace));sys.stdout.flush()
                print(trace,seed,mode,*[y.get(k,0)for k in ['macro','direct_added','extra','repaired','pcs_changed','first_changed_after','last_changed_after','unchanged_tail','shift_tail','cycle_delta']],file=sys.stderr,flush=True)
if __name__=='__main__':main()
