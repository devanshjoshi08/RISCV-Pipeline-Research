from hidden_run import *
from pathlib import Path
fields='case lag model recent n miss affected fixes harm same_fix same_harm'.split()
def build_readage():
 build()
 d=ROOT/'temp/readage';d.mkdir(exist_ok=True)
 src=Path('hidden.cc').read_text()
 edits=[
   ('static CBP2025 bp;','static CBP2025 bp;\n#include "readage.h"'),
   (' deque<Event> q;',' deque<Event> q;age::Monitor run;'),
   ('    bool hidden=!e.hit&&!e.tk;', '    run.update(e);bool hidden=!e.hit&&!e.tk;'),
   ('        bool miss=e.hit&&pred!=e.tk;', '        run.observe(e,pred,e.n>=start);bool miss=e.hit&&pred!=e.tk;'),
   ('ht::print(name,label,packed);','ht::print(name,label,packed);run.dump(name);')]
 for needle,after in edits:
   assert src.count(needle)==1,needle
   src=src.replace(needle,after)
 (d/'readage.cc').write_text(src)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-Itemp/hidden_source',d/'readage.cc','-lz','-llzma','-lzstd','-o','temp/readage_run'],check=True)
def run():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--label',required=True);p.add_argument('--match',default='.')
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 if not a.reuse:build_readage()
 for ds in a.datasets:
  with open(f'readage-{a.label}-{ds}.csv','w') as fp:
   print(','.join(fields),file=fp)
   for case,path,width,count,*_ in series(ds):
     if not re.search(a.match,case):continue
     cmd=['temp/readage_run',path,width,count,case,4096,64,1<<63,2,-1,0,0,-1,-1,0]
     r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
     if r.returncode:raise ValueError((cmd,r.stderr[-1300:]))
     y=r.stdout.strip().split(',')
     records=[l.split(',')[1:] for l in r.stderr.splitlines() if l.startswith('AGE,')]
     assert len(records)==140
     total=0;near=0
     for z in records:
        v=dict(zip(fields[1:],map(int,z[1:])))
        assert len(z)==len(fields)
        if v['lag']==1 and not v['model']:total+=v['miss'];near+=v['miss']*v['recent']
        print(*z,sep=',',file=fp)
     assert total==int(y[12])
     print(ds,case,total,near,flush=True)
     fp.flush()
if __name__=='__main__':run()
