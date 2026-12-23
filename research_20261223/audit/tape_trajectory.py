"""Same-prefix offline coupling diagnosis and an on-line post-trigger alternative."""
import argparse,csv,gzip,hashlib,os,struct,subprocess,sys,tempfile
from pathlib import Path
import rng_trajectory as rng
from delta_probe import build_lib,compile_bp,source_root,HERE,sub,check
from trajectory_perturb import inject,compare,MODES,FIELDS
SITES=[1417,1426,1430,1697,1749,1751]
EXTRA='stock input_sha256 treatment paired_control preseed_sha256 draws speculative_draws native_common tape_miss missing_from_trial common_raw_changed masked_changed common_applied_changed first_mask_phase first_mask_query first_mask_site forced_changes forced_before_flip misses_before_flip tape_sha256'.split()
N=2400001*2*len(SITES)
def instrument(p,s):
    result=inject(p,s)
    p.write_text(sub(p.read_text(),'if(action>=2)bubble=true;','if(action>=2&&action<=4)bubble=true;'))
    return result
def patch(d,name):
    check(name=='pip',name)
    p=d/'cbp2016_tage_sc_l.h'
    sites=[i for i,l in enumerate(p.read_text().splitlines(),1) if 'MYRANDOM ()' in l and 'int MYRANDOM' not in l]
    check(sites==SITES,sites)
    rng.patch(d,name);s=p.read_text()
    check(s.count('if(rq_mode==2){')==2,'callback count')
    s=s.replace('if(rq_mode==2){','if(rq_mode==2&&::bdp::acted){')
    s=sub(s,'const bool latch=rq_mode==1||rq_mode==2;','const bool latch=rq_mode==2&&::bdp::acted;')
    for i in range(len(SITES)):s=s.replace('MYRANDOM (__LINE__)',f'MYRANDOM ({i})',1)
    check('MYRANDOM (__LINE__)'not in s,'unexpected draw')
    s=sub(s,'static FILE* rq_out(){',r'''static const uint8_t* load_schedule(){
    static std::vector<uint8_t> table=[](){
        std::vector<uint8_t> v(2400001*12);
        auto* in=std::fopen(std::getenv("TAPE"),"rb");
        if(!in||std::fread(v.data(),1,v.size(),in)!=v.size()||std::fgetc(in)!=EOF)std::abort();
        std::fclose(in);return v;
    }();
    return table.data();
}
static FILE* rq_out(){''')
    pos=s.index('            struct Draw{uint64_t start,path,ptr;')
    end=s.index('            return (Seed & 0xFFFFFFFF);',pos)
    s=s[:pos]+r'''            struct Draw{uint32_t macro,phase;uint8_t site,native,given,source;};
            static_assert(sizeof(Draw)==12);
            if(!rq_macro||rq_macro>2400000||site>=6||(rq_count&(1u<<site)))std::abort();
            rq_count|=(1u<<site);
            uint8_t low=Seed&127,given=low,source=0;
            if(rq_mode==4){
                uint8_t val=load_schedule()[12*rq_macro+site+6*rq_callback];
                if(val<128){given=val;source=1;}else source=2;
            }
            Draw r{uint32_t(rq_macro),uint32_t(::bdp::macro),uint8_t(site+6*rq_callback),low,given,source};
            if(std::fwrite(&r,sizeof(r),1,rq_out())!=1)std::abort();
            return int((Seed&0xFFFFFF80u)|given);
'''+s[end+len('            return (Seed & 0xFFFFFFFF);'):]
    p.write_text(s)
def make_tape(raw):
    tape=bytearray(b'\xff')*N
    for m,phase,i,n,g,s in struct.iter_unpack('<IIBBBB',raw):
        j=12*m+i
        if s or n!=g or tape[j]!=255:raise ValueError((m,i,n,g,s))
        tape[j]=n
    return tape
def mask(i,n):
    i=i%6
    if i==0:return bool(n&31)
    if i==1:return n<32
    if i==2:return n&1
    if i==3:return (n&7)==0
    if i==4:return n&3
    return (n&3)==0
def diagnose(raw,tape,y,original_n):
    z=dict(draws=len(raw)//12,speculative_draws=0,native_common=0,tape_miss=0,common_raw_changed=0,masked_changed=0,common_applied_changed=0,
           first_mask_phase=0,first_mask_query=0,first_mask_site=0,forced_changes=0,forced_before_flip=0,misses_before_flip=0)
    first=y.get('macro',0)+y.get('first_changed_after',0) if y.get('first_changed_after')else 2400001
    for m,c,i,n,g,s in struct.iter_unpack('<IIBBBB',raw):
        z['speculative_draws']+=i<6
        orig=tape[12*m+i]
        if orig>=128:
            if s==1:raise ValueError((m,i,'spurious match'))
            z['tape_miss']+=1;z['misses_before_flip']+=c<first
            continue
        z['native_common']+=1
        if orig!=n:
            z['common_raw_changed']+=1
            if mask(i,orig)!=mask(i,n):
                z['masked_changed']+=1
                if not z['first_mask_phase']:z.update(first_mask_phase=c,first_mask_query=m,first_mask_site=SITES[i%6])
        if g!=orig:z['common_applied_changed']+=1
        if g!=n:z['forced_changes']+=1;z['forced_before_flip']+=c<first
        if s==1 and g!=orig:raise ValueError((m,i,'replay mismatch'))
    z['missing_from_trial']=original_n-z['native_common']
    return z
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,default=source_root()/'large');p.add_argument('--archives',type=Path,default=HERE/'.cbp_external')
    p.add_argument('--root',type=Path,default=HERE.parent/'scratch/traces/cbp')
    p.add_argument('--windows',nargs='+',default=['web_0_0','int_0_0'])
    p.add_argument('--seeds',nargs='+',type=int,default=[700000,1600000])
    p.add_argument('--tables',type=Path,default=HERE/'rng_tapes');p.add_argument('--corrected',action='store_true')
    p.add_argument('--causal',action='store_true')
    p.add_argument('--reference',type=Path,default=HERE/'rng_frozen.csv')
    a=p.parse_args();a.tables.mkdir(exist_ok=True,parents=True)
    writer=csv.DictWriter(sys.stdout,fieldnames=FIELDS+EXTRA,restval=0,lineterminator='\n');writer.writeheader()
    fixed=not a.corrected
    reference={(r['trace'],int(r['threshold'])):r for r in csv.DictReader(open(a.reference)) if r['rng']=='original'}if fixed and a.reference.exists()else {}
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        t=Path(t);lib=t/'base';build_lib(a.src,lib,fixed,False,True,True,instrument)
        d=t/'pip';compile_bp(lib,'pip',d,a,patch)
        for trace in a.windows:
            file=(a.root/(trace+'.gz')).resolve()
            digest=hashlib.sha256(file.read_bytes()).hexdigest()
            dest=t/'test.bin';log=t/'rng.bin';tp=t/'table.bin'
            cases=[(0,'record'),(0,'replay')]+[(n,k) for n in a.seeds for k in ['native','tape']]
            if a.causal:cases += [(a.seeds[0],'local-control'),(a.seeds[0],'local-delay')]
            for seed,kind in cases:
                policy=4 if kind in ['replay','tape']else 2 if kind.startswith('local')else 0
                action=5 if kind=='local-control'else 3 if seed else 0
                env=dict(os.environ,CRACK='2',DELTA_SIZE='256',DELTA_LAG='2',DELTA_LIVE='0',DELTA_VIEW='0',DELTA_PC='0',SOURCE_MODE='0',DBRANCHES=str(dest),ROI_ONLY='0',THRESHOLD=str(seed),ACTION=str(action),RNG_MODE=str(policy),RNG_LOG=str(log),RNG_INITIAL='0',RNG_INTERVAL='4096',TAPE=str(tp))
                r=subprocess.run([d/'probe',file],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
                check(r.returncode==0,(trace,kind,seed,r.stdout[-1000:]))
                info,=[list(map(int,line.split()[1:])) for line in r.stdout.splitlines() if line.startswith('DBASE ')]
                body=dest.read_bytes();raw=log.read_bytes()
                n=next(int(line.split()[4])for line in r.stdout.splitlines() if line.startswith('BDELT 0 0 '))
                ref=dict(base_errors=n,roi_cycles=info[6],roi_fetch=info[5],warm_fingerprint=info[8])
                if kind=='record':
                    native=body;tape=make_tape(raw);tp.write_bytes(tape);original_n=len(raw)//12
                    tape_sha=hashlib.sha256(tape).hexdigest()
                    filename=a.tables/f"{trace}.{'stock'if fixed else 'corrected'}.bin.gz"
                    if filename.exists():check(gzip.decompress(filename.read_bytes())==tape,filename)
                    else:filename.write_bytes(gzip.compress(tape,compresslevel=1,mtime=0))
                    native_ref=ref
                if kind=='local-control':alternative=body;alternative_ref=ref
                if kind=='local-delay':base=alternative;row=alternative_ref;against='local-control'
                else:base=native;row=native_ref;against='record'
                y=compare(base,body,seed,'delay'if seed else 'noop',row,info,fixed)
                if kind in ['native','record'] and (trace,seed) in reference:
                    check(y['stream_hash']==reference[trace,seed]['stream_hash'],(trace,seed,'native divergence'))
                z=diagnose(raw,tape,y,original_n)
                if kind=='replay':check(not z['tape_miss'] and not z['common_raw_changed'] and not z['missing_from_trial'] and row==ref,(trace,z))
                if policy==4:check(not z['common_applied_changed'],(trace,z))
                pos=next((j for j,e in enumerate(struct.iter_unpack('<QIIII',body)) if e[3]>=seed),0)if seed else 0
                before=hashlib.sha256(body[:pos*24]).hexdigest()
                check(native[:pos*24]==body[:pos*24],(trace,seed,'changed prefix'))
                writer.writerow(dict(y,**z,profile='pip',trace=trace,stock=int(fixed),input_sha256=digest,treatment=kind,paired_control=against,preseed_sha256=before,tape_sha256=tape_sha));sys.stdout.flush()
                print(trace,seed,kind,*[y.get(k,0)for k in ['baseline_errors','extra','repaired','first_changed_after','unchanged_tail','cycle_delta']],*[z[k] for k in ['tape_miss','common_raw_changed','masked_changed','forced_before_flip']],file=sys.stderr,flush=True)
if __name__=='__main__':main()
