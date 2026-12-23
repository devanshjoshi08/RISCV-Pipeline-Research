from hidden_run import *
from pathlib import Path
fields='case mode slots rule duplicate blocks control bad hidden issued used disagree dir path extra stop masked addr same'.split()
def build_hazard():
 build()
 d=ROOT/'temp/hazard';d.mkdir(exist_ok=True)
 src=Path('hidden.cc').read_text()
 edits=[
   ('static CBP2025 bp;','static CBP2025 bp;\n#include "hazard.h"'),
   (' deque<Event> q;',' deque<Event> q;haz::Block run;'),
   ('    bool hidden=!e.hit&&!e.tk;', '    run.update(e);bool hidden=!e.hit&&!e.tk;'),
   ('   label=mode;', '   run.init(entries,f.shift,f.start);label=mode;'),
   ('     drain(e.n);','     if(e.packet!=run.packet)run.open(e);drain(e.n);'),
   ('        bool miss=e.hit&&pred!=e.tk;', '        run.observe(e,pred);bool miss=e.hit&&pred!=e.tk;'),
   ('     if(see||sc){', '     if(e.type!=COND)run.observe(e,false);if(see||sc){'),
   ('ht::print(name,label,packed);','ht::print(name,label,packed);run.dump(name,label);')]
 for needle,after in edits:
   assert src.count(needle)==1,needle
   src=src.replace(needle,after)
 (d/'hazard.cc').write_text(src)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-Itemp/hidden_source',d/'hazard.cc','-lz','-llzma','-lzstd','-o','temp/hazard_run'],check=True)
def run():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--label',required=True);p.add_argument('--match',default='.')
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 if not a.reuse:build_hazard()
 for ds in a.datasets:
  with open(f'hazard-{a.label}-{ds}.csv','w') as fp:
   print(','.join(fields),file=fp)
   for case,path,width,count,*_ in series(ds):
     if not re.search(a.match,case):continue
     cmd=['temp/hazard_run',path,width,count,case,4096,64,1<<63,2,-1,0,0,-1,-1,0]
     r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
     if r.returncode:raise ValueError((cmd,r.stderr[-1300:]))
     y=r.stdout.strip().split(',')
     records=[l.split(',')[1:] for l in r.stderr.splitlines() if l.startswith('HAZ,')]
     assert len(records)==50
     total=0;bad=0
     for z in records:
        v=dict(zip(fields[1:],map(int,z[1:])))
        assert len(z)==len(fields) and v['dir']+v['hidden']==v['path']+v['extra']
        if not v['rule']:total+=v['control'];bad+=v['bad']
        print(*z,sep=',',file=fp)
     assert bad or total==int(y[12])
     print(ds,case,total,int(y[12]),bad,flush=True)
     fp.flush()
if __name__=='__main__':run()
