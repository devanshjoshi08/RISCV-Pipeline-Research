import csv,sys,os,shutil,tempfile,subprocess
from native import here,source_root,patch,build,sub,COLS
def fit(d):
  patch(d)
  path=d/'lib/uarchsim.cc';s=path.read_text()
  k='void uarchsim_t::step(db_t *inst)'
  s=('#include "traverse.h"\nextern bool walk_dir,walk_use,walk_initial;\n'+k).join(s.rsplit(k,1))
  k='   bool br_mispred = false;'
  s=sub(s,k,'''   walk::before(inst,predict_cycle,exec_cycle,piece);
   walk_use=walk::emit;walk_dir=walk::answer;
'''+k)
  k='   window_audit::sample(inst->pc,predict_cycle,exec_cycle,no_miss_fetch,fetch_cycle,observed_issue,'
  s=sub(s,k,'   walk::after(inst,walk_initial);\n'+k)
  s=sub(s,'   window_audit::report(cycle);','   window_audit::report(cycle);\n   walk::report();')
  path.write_text(s)
  path=d/'lib/bp.cc';s=path.read_text()
  s=sub(s,'      misp = (pred_taken != taken);','''      walk_initial=pred_taken;
      if(walk_use)pred_taken=walk_dir;
      misp = (pred_taken != taken);''')
  path.write_text('bool walk_dir=false,walk_use=false,walk_initial=false;\n'+s)
  shutil.copy(here/'symbols/traverse.h',d/'lib')
  if '--branch' in sys.argv:
    shutil.copy(here.parent/'branches/rank_branch.hh',d/'lib')
    p=d/'lib/traverse.h';v=p.read_text()
    k='         if(policy==4){emit=true;answer=a->is_taken;}'
    v=sub(v,k,'''
         if(policy>=6&&policy<=8){
            int hint=heapctrl::suggest(j,actual,int(policy)-6);
            emit=hint>=0;answer=hint==1;
         }
'''+k)
    k='   if(window_audit::macros<400000||a->pc!=top+0xf184)return;'
    v=sub(v,k,'''   if(a->is_last_piece)heapctrl::note(a->pc,a->is_taken,window_audit::macros+1);
'''+k)
    p.write_text('#include "rank_branch.hh"\n'+v)
def main():
 work=here/'.build'/('walk_branch' if '--branch' in sys.argv else 'walk_native')
 if '--build' in sys.argv or not work.exists():
    tmp=__import__('pathlib').Path(tempfile.mkdtemp(dir=here/'.build'))/'stage'
    build(source_root()/'large',tmp,customize=fit)
    if work.exists():work.rename(tmp.with_name('previous'))
    tmp.rename(work)
 fields='epochs events visited site projected keyed late actualready slotknown attempts correct initial fixed hurt'.split()
 out=csv.writer(sys.stdout,lineterminator='\n')
 out.writerow(['config','lag','step','ways','policy',*fields,*COLS])
 name=os.getenv('W_INPUT','int_1_0')
 for params in sys.argv[1:]:
   if params.startswith('--'):continue
   c,lag,step,ways,ps=params.split(':')
   args={'normal':[],'narrow':['-w','256','-F','8,2,1,1,1','-A','6','-M','3'],'perfect':['-d']}[c]
   for policy in ps.split(','):
    env=dict(os.environ,TARGET='0xfffff0d8f184',CHECKPOINTS='0',TARGET_ORACLE='0',PAIRMAP='3',W_LAG=lag,W_STEP=step,W_WAYS=ways,W_POLICY=policy)
    p=subprocess.run([work/'probe',*args,here.parent/'scratch/traces/cbp'/(name+'.gz')],text=True,capture_output=True,env=env,cwd=work)
    if p.returncode:raise RuntimeError(p.stdout[-600:]+p.stderr[-600:])
    def get(key):
      record,=[x for x in p.stdout.splitlines()if x.startswith(key+' ')]
      return list(map(int,record.split()[1:]))
    t=get('WINDOW_AUDIT');w=get('WALK')
    assert t[0]==2400000 and (name!='int_1_0'or w[3]==28142) and len(w)==len(fields)
    out.writerow([c,lag,step,ways,policy,*w,*t]);sys.stdout.flush()
main()
