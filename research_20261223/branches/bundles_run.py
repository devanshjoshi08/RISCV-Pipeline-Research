from hidden_run import *
from pathlib import Path
fields='case mode secondary limit packets gaps n base fixed older either any ref upgrade fixed_new opp fix hurt missing found wins loss shifts oldfresh'.split()
def build_bundles():
 build()
 d=ROOT/'temp/bundles';d.mkdir(exist_ok=True)
 src=Path('hidden.cc').read_text()
 edits=[
   ('static CBP2025 bp;','static CBP2025 bp;\n#include "bundles.h"'),
   (' deque<Event> q;',' deque<Event> q;allpos::Reuse run;'),
   ('    bool hidden=!e.hit&&!e.tk;', '    run.update(e);bool hidden=!e.hit&&!e.tk;'),
   ('   label=mode;', '   run.setup(f);label=mode;'),
   ('     drain(e.n);','     run.issue(e.id);drain(e.n);'),
   ('        bool miss=e.hit&&pred!=e.tk;', '        if(e.hit&&e.n>=start)run.score(e,pred);bool miss=e.hit&&pred!=e.tk;'),
   ('ht::print(name,label,packed);','ht::print(name,label,packed);run.dump(name,label);')]
 for needle,after in edits:
   assert src.count(needle)==1,needle
   src=src.replace(needle,after)
 (d/'bundles.cc').write_text(src)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-Itemp/hidden_source',d/'bundles.cc','-lz','-llzma','-lzstd','-o','temp/bundles_run'],check=True)
def run():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--label',required=True);p.add_argument('--match',default='.')
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 if not a.reuse:build_bundles()
 for ds in a.datasets:
  with open(f'bundles-{a.label}-{ds}.csv','w') as fp:
   print(','.join(fields),file=fp)
   for case,path,width,count,*_ in series(ds):
     if not re.search(a.match,case):continue
     cmd=['temp/bundles_run',path,width,count,case,4096,64,1<<63,2,-1,0,0,-1,-1,0]
     r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
     if r.returncode:raise ValueError((cmd,r.stderr[-1300:]))
     y=r.stdout.strip().split(',')
     records=[l.split(',')[1:] for l in r.stderr.splitlines() if l.startswith('BUNDLE,')]
     assert len(records)==8
     for z in records:
        v=dict(zip(fields[1:],map(int,z[1:])))
        assert len(z)==len(fields) and v['n']==int(y[11]) and v['ref']==int(y[12])
        assert v['wins']-v['loss']==v['fixed']-v['either']
        print(*z,sep=',',file=fp)
        if v['limit']==32:print(ds,case,v['secondary'],v['n'],v['ref'],v['fixed'],v['fixed']-v['either'],v['fix']-v['hurt'],flush=True)
     fp.flush()
if __name__=='__main__':run()
