import csv,sys,tempfile,os,shutil,subprocess
from pathlib import Path
from native import here,patch,source_root,build,sub,COLS
def customize(d):
 patch(d)
 p=d/'lib/uarchsim.cc';s=p.read_text()
 k='   spdlog::debug("Stepping, FC: {}",fetch_cycle);'
 a,b=s.rsplit('void uarchsim_t::step(db_t *inst)',1)
 b=sub(b,k,'#include "occupancy.h"\n'+k)
 p.write_text(a+'void uarchsim_t::step(db_t *inst)'+b)
 shutil.copy(here/'symbols/occupancy.h',d/'lib')
def main():
 work=here/'.build/software'
 if '--build' in sys.argv or not work.exists():
    tmp=Path(tempfile.mkdtemp(dir=here/'.build'))/'stage'
    build(source_root()/'large',tmp,customize=customize)
    if work.exists():work.rename(tmp.with_name('previous'))
    tmp.rename(work)
 out=csv.writer(sys.stdout,lineterminator='\n')
 out.writerow(['name','config','control','uops',*COLS])
 for name in sys.argv[1:]:
   if name.startswith('--'):continue
   for c in os.getenv('CONFIG','normal').split(','):
    args={'normal':[],'narrow':['-w','256','-F','8,2,1,1,1','-A','6','-M','3']}[c]
    for mode in os.getenv('MODES','0,1,2,3').split(','):
      env=dict(os.environ,TARGET='0xfffff0d8f184',TARGET_ORACLE='0',CHECKPOINTS='0',PAIRMAP='3',SOFTWARE=mode)
      p=subprocess.run([work/'probe',*args,here.parent/'scratch/traces/cbp'/(name+'.gz')],text=True,capture_output=True,env=env,cwd=work)
      if p.returncode:raise RuntimeError(p.stdout[-600:]+p.stderr[-600:])
      def get(key):
        r,=[x for x in p.stdout.splitlines()if x.startswith(key+' ')]
        return list(map(int,r.split()[1:]))
      t=get('WINDOW_AUDIT');w=get('PAIR')
      assert t[0]==2400000 and len(t)==len(COLS)
      out.writerow([name,c,mode,w[0],*t]);sys.stdout.flush()
main()
