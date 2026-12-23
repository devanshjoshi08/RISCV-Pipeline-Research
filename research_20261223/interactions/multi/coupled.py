"""Replay a fixed stream of conditional miss bits while varying split hazards.

Additional MODE bits 16 and 32 include second-line accesses and force all
data outputs of a multi-result load to wait for the slowest, respectively.
MODE 32 is an adverse sensitivity, never a proposed realistic baseline.
"""
import csv,hashlib,os,pathlib,subprocess,sys,time,argparse
sys.dont_write_bytecode=True
from timing import base,here,build,source_root,customize as original,COLS,sub

def customize(dest):
    original(dest)
    h=dest/'lib/uarchsim.cc';s=h.read_text()
    s=sub(s,'namespace multi {','''namespace multi {
static uint64_t loadtail=0, storetail=0, exposed=0, wait=0, paired=0, pairlate=0, pairwait=0, ncond=0;
static FILE *stream=nullptr;
static bool replay(bool result,db_t *inst){
   if(!is_cond_br(inst->insn_class))return result;
   static bool writing=window_audit::env("SAVE_MISSES")!=0;
   if(!stream)stream=fopen("conditional.bin",writing?"wb":"rb");
   assert(stream);++ncond;
   uint64_t key=(inst->pc<<2)|(uint64_t(inst->is_taken)<<1)|uint64_t(result);
   if(writing){assert(fwrite(&key,sizeof(key),1,stream)==1);return result;}
   uint64_t other=0;
   assert(fread(&other,sizeof(other),1,stream)==1);
   assert((key>>1)==(other>>1));
   return other&1;
}''')
    s=sub(s,'   if (!PERFECT_BRANCH_PRED && BP.predict(seq_no, piece, inst->insn_class, inst->pc, inst->next_pc, predict_cycle))',
          '''   if (!PERFECT_BRANCH_PRED && multi::replay(BP.predict(seq_no, piece, inst->insn_class, inst->pc, inst->next_pc, predict_cycle),inst))''')
    s=sub(s,'      // Search of SQ takes 1 cycle after AGEN cycle.','''      uint64_t last=inst->addr+inst->size-1;
      bool split=last/L1_BLOCKSIZE!=inst->addr/L1_BLOCKSIZE;
      uint64_t data_tail=(split&&(mode&16)&&!PERFECT_CACHE) ? L1.access(exec_cycle,true,last) : data_cache_cycle;
      if(split&&window_audit::macros>=400000){
         multi::loadtail++;
         if(data_tail>data_cache_cycle){
            multi::exposed++;
            multi::wait+=data_tail-data_cache_cycle;
         }
      }
      // Search of SQ takes 1 cycle after AGEN cycle.''')
    s=sub(s,'            temp_cycle = MAX(temp_cycle, data_cache_cycle);','''            uint64_t available=addr/L1_BLOCKSIZE==inst->addr/L1_BLOCKSIZE ? data_cache_cycle : data_tail;
            temp_cycle=MAX(temp_cycle,available);''')
    s=sub(s,'         data_cache_cycle = L1.access(exec_cycle, true, inst->addr);','''         data_cache_cycle = L1.access(exec_cycle, true, inst->addr);
      uint64_t last=inst->addr+inst->size-1;
      if(last/L1_BLOCKSIZE!=inst->addr/L1_BLOCKSIZE){
         if(window_audit::macros>=400000)multi::storetail++;
         if((mode&16)&&WRITE_ALLOCATE&&!PERFECT_CACHE) data_cache_cycle=std::max(data_cache_cycle,L1.access(exec_cycle,true,last));
      }''')
    s=sub(s,'   // Update SQ byte timestamps.','''   static uint8_t pair[16];static uint8_t count=0;
   if(!piece)count=0;
   if(inst->is_load && inst->D.valid && inst->D.log_reg!=RFZERO){
      auto d=inst->D.log_reg;
      if(std::find(pair,pair+count,d)==pair+count){assert(count<16);pair[count++]=d;}
   }
   if(inst->is_last_piece && count>1){
      uint64_t high=0,low=UINT64_MAX;
      for(unsigned j=0;j<count;j++){high=std::max(high,RF[pair[j]]);low=std::min(low,RF[pair[j]]);}
      if(window_audit::macros>=400000){multi::paired++;multi::pairlate+=high>low;multi::pairwait+=high-low;}
      if(mode&32)for(unsigned j=0;j<count;j++)RF[pair[j]]=high;
   }
   // Update SQ byte timestamps.''')
    s=sub(s,'   window_audit::report(cycle);','''   window_audit::report(cycle);
   if(multi::stream){
      if(!window_audit::env("SAVE_MISSES"))assert(fgetc(multi::stream)==EOF);
      assert(fclose(multi::stream)==0);
   }
   std::cout<<"PAIR "<<multi::loadtail<<" "<<multi::storetail<<" "<<multi::exposed<<" "<<multi::wait<<" "<<multi::paired<<" "<<multi::pairlate<<" "<<multi::pairwait<<" "<<multi::ncond<<std::endl;''')
    h.write_text(s)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=pathlib.Path,default=source_root())
    p.add_argument('--profiles',nargs='+',default=['large'])
    p.add_argument('--names',nargs='+',required=True)
    p.add_argument('--modes',nargs='+',default=['0:0','0:6','0:8','0:15','1:7','2:7','2:23','2:55'])
    p.add_argument('--configs',nargs='+',default=['default'])
    p.add_argument('--build',action='store_true')
    p.add_argument('--out',required=True)
    p.add_argument('--selection',type=pathlib.Path)
    options=p.parse_args()
    d=here/'.tmp';d.mkdir(exist_ok=True)
    out=here/(options.out+'.tmp');started=time.monotonic()
    data={}
    for origin in ['cbp','cbp_extra']:
        for row in csv.DictReader((base/'inputs'/(origin+'_windows.csv')).open()):
            path=base/'scratch/traces'/origin/row['path']
            if path.stem in options.names:
                digest=hashlib.sha256(path.read_bytes()).hexdigest()
                assert digest==row['gzip_sha256'] and path.stem not in data
                data[path.stem]=(path,digest,int(row['instructions']))
    assert set(data)==set(options.names)
    with out.open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['name','profile','config','crack','mode','sha256','pinned_misses','uops','aliased','earlier','later','wait','maxfix','maxwait','loadtail','storetail','slower_tail','tailwait','paired','pairlate','pairwait','allcond']+COLS)
        for profile in options.profiles:
            run=d/(profile+('-selected' if options.selection else '-coupled'))
            def build_custom(dest):
                customize(dest)
                if options.selection:
                    from restrict_sites import apply
                    apply(dest)
            if options.build:build(options.src/profile,run,crack=True,customize=build_custom)
            for name in options.names:
                path,digest,n=data[name]
                if options.selection:
                    from restrict_sites import write_set
                    expected=write_set(options.selection,name,run/'sites.list')
                for config in options.configs:
                    args={'default':[],'narrow':['-w','256','-F','8,2,1,1,1','-A','6','-M','3'],'perfect':['-d']}[config]
                    refs={};same=None
                    for step,trial in enumerate(options.modes):
                        crack,mode=map(int,trial.split(':'))
                        env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK=str(crack),MULTI=str(mode),SAVE_MISSES=str(int(step==0)))
                        env.pop('RECORD_TIMING',None)
                        result=subprocess.run([run/'probe',*args,path],text=True,cwd=run,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
                        if result.returncode:raise RuntimeError(result.stdout[-3000:])
                        def extract(tag):
                            v,=[line for line in result.stdout.splitlines() if line.startswith(tag+' ')]
                            return list(map(int,v.split()[1:]))
                        audit=extract('WINDOW_AUDIT');diagnostic=extract('MULTI');pair=extract('PAIR')
                        stream=run/'conditional.bin'
                        if options.selection and mode&448:
                            assert crack==2 and diagnostic[1]==expected[mode&448],(name,trial,diagnostic,expected)
                        assert audit[0]==n and len(audit)==len(COLS) and len(diagnostic)==7 and len(pair)==8 and stream.stat().st_size==pair[7]*8
                        common=(diagnostic[0],audit[10])
                        assert refs.setdefault(crack,common)==common
                        fixed=(audit[6],audit[7],pair[7],hashlib.sha256(stream.read_bytes()).hexdigest())
                        if same is None:same=fixed
                        else:assert fixed==same
                        writer.writerow([name,profile,config,crack,mode,digest,fixed[-1]]+diagnostic+pair+audit);f.flush()
                        print(round(time.monotonic()-started,1),profile,name,config,trial,audit[3],audit[7],pair,flush=True)
                    stream.unlink()
    out.replace(here/options.out)

if __name__=='__main__':main()
