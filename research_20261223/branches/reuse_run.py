from hidden_run import *
from pathlib import Path
fields='n nohit any fresh recent repeat full negative ideal exact epochs phys small alt one four pass first repeats b16 b8 b4 b2'.split()
def build_reuse():
 build()
 d=ROOT/'temp/reuse';d.mkdir(exist_ok=True)
 orig=ROOT/'temp/hidden_source'
 for f in ['LICENSE','parts.h']:(d/f).write_bytes((orig/f).read_bytes())
 for old,new,edits in [
   (orig/'seznec_cbp2025.h','seznec_cbp2025.h',[
     ('    int PATH =  ((PCBR', '    rr::shift(T);\n    int PATH =  ((PCBR'),
     ('NA++;ht::placed_bank=i;', 'rr::write((BANK1+i)%NBANK);NA++;ht::placed_bank=i;')]),
   (ROOT/'hidden.cc','reuse.cc',[
     ('#include "hidden_route.h"','#include "hidden_route.h"\n#include "reuse.hpp"'),
     ('           bool provider=e.hit&&HitBank>0;', '''           if(e.hit)rr::record(e.pc,e.packet,bp.active_hist.phist,HitBank,AltBank,BANK1,GGI[0],GTAG,m,e.n>=start);
           bool provider=e.hit&&HitBank>0;'''),
     ('ht::print(name,label,packed);','ht::print(name,label,packed);rr::dump(name,label);')])]:
   source=old.read_text()
   for needle,after in edits:
     assert source.count(needle)==1
     source=source.replace(needle,after)
   (d/new).write_text(source)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-I'+str(d),d/'reuse.cc','-lz','-llzma','-lzstd','-o','temp/reuse_run'],check=True)
def run():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--label',required=True)
 p.add_argument('--modes',nargs='+',type=int,default=[63])
 p.add_argument('--size',type=int,default=4096)
 p.add_argument('--match',default='.')
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 if not a.reuse:build_reuse()
 for ds in a.datasets:
  with open(f'reuse-{a.label}-{ds}.csv','w') as fp:
   print('case,mode,targets,errors,'+','.join(fields),file=fp)
   for case,path,width,count,*_ in series(ds):
     if not re.search(a.match,case):continue
     cmd=['temp/reuse_run',path,width,count,case,a.size,64,sum(1<<m for m in a.modes),2,-1,0,0,-1,-1,0]
     r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
     if r.returncode:raise ValueError((cmd,r.stderr[-1300:]))
     out={int(l.split(',')[2]):l.split(',') for l in r.stdout.strip().splitlines()}
     records=[l.split(',') for l in r.stderr.splitlines() if l.startswith('REUSE,')]
     assert len(records)==len(a.modes)
     for z in records:
        m=int(z[2]);y=out[m];v=dict(zip(fields,map(int,z[3:])))
        assert len(z)==len(fields)+3 and v['n']==int(y[11])
        print(case,m,y[13],y[12],*z[3:],sep=',',file=fp)
        print(ds,case,m,v['n'],*[round(v[k]*100/max(1,v['n']*28),2) for k in ('ideal','exact','phys','epochs','b8')],flush=True)
     fp.flush()
if __name__=='__main__':run()
