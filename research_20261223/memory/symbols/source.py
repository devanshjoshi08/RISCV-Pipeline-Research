import csv,sys,subprocess,os,tempfile,shutil,hashlib
from native import build,patch,sub,source_root,here,COLS

def customize(d):
    patch(d)
    path=d/'lib/trace_reader.h';src=path.read_text()
    src=sub(src,'    bool paired_gpr,pair_cross;', '    bool paired_gpr,pair_cross,addr_scalar;\n    uint8_t mate;')
    src=sub(src,'        inst->paired_gpr=pair;', '''        inst->paired_gpr=pair;
        inst->addr_scalar=(mMemPieces==1||pair);
        inst->mate=pair&&inst->is_store?mInstr.mInRegs.at(1+mInstr.mHasRegOffset+1-mProcessedPieces):65;''')
    path.write_text(src)
    path=d/'lib/uarchsim.cc';src=path.read_text()
    # Include after db_t, RF and parameter definitions and probe helper.
    k='void uarchsim_t::step(db_t *inst)'
    src=('#include "source.h"\n'+k).join(src.rsplit(k,1))
    k='   // Update destination register timestamp.'
    src=sub(src,k,'   source_order::verify(inst,RF,observed_issue,exec_cycle);\n'+k)
    k='   window_audit::report(cycle);'
    src=sub(src,k,k+'\n   source_order::print();')
    path.write_text(src)
    shutil.copy(here/'symbols/source.h',d/'lib/')

def run():
    work=here/'.build/pair_source'
    if '--build' in sys.argv or not work.exists():
      tmp=Path(tempfile.mkdtemp(dir=here/'.build'))/'stage'
      build(source_root()/'large',tmp,customize=customize)
      if work.exists():work.rename(tmp.with_name('previous'))
      tmp.rename(work)
    fields='tested matched before changed cycles use done branch usechanged'.split()
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['name','mode','roi_cycles','misses']+[prefix+'_'+k for prefix in ('scalar','pair')for k in fields]+['maxage','rejected'])
    for row in csv.DictReader((here/'data/symbol.native.csv').open()):
      name=row['name'];mode=int(row['mode'])
      if mode not in (0,3) or (sys.argv[1:] and name not in sys.argv and '--all' not in sys.argv):continue
      path=here.parent/'scratch/traces/cbp'/(name+'.gz')
      assert hashlib.sha256(path.read_bytes()).hexdigest()==row['digest']
      env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',PAIRMAP=str(mode))
      p=subprocess.run([work/'probe',path],cwd=work,text=True,capture_output=True,env=env)
      if p.returncode:raise RuntimeError(p.stdout[-500:]+p.stderr[-500:])
      for line in p.stderr.splitlines():
         if line.startswith(('EARLY ','DIRECT ')):print(name,mode,line,file=sys.stderr)
      def get(key):
         r,=[line for line in p.stdout.splitlines()if line.startswith(key+' ')]
         return list(map(int,r.split()[1:]))
      t=get('WINDOW_AUDIT');s=get('SOURCES')
      assert t==[int(row[k])for k in COLS]
      assert len(s)==2*len(fields)+2
      writer.writerow([name,mode,t[3],t[7],*s]);sys.stdout.flush()
run()
