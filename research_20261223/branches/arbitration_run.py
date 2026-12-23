from hidden_run import *
from pathlib import Path
fields='case base pick slots blocks n issued wrong work ignored reissued chosen_wrong fix hurt redirect'.split()
def build_arbitration():
 build()
 d=ROOT/'temp/arbitration';d.mkdir(exist_ok=True)
 from slot_build import prepare
 prepare(d)
 if os.getenv('USE_BIM'):
    hdr='seznec_cbp2025.h'
    st=(ROOT/'temp/hidden_source'/hdr).read_text()
    needle='    ALTCONF= TAGECONF;'
    assert st.count(needle)==1
    (d/hdr).write_text(st.replace(needle,'    BIMCONF=TAGECONF;BIMPRED=(BIM>=0);'+needle))
    (d/'LICENSE').write_bytes((ROOT/'temp/hidden_source'/'LICENSE').read_bytes())
 elif (d/'seznec_cbp2025.h').exists():
    (d/'seznec_cbp2025.h').unlink()
 src=Path('hidden.cc').read_text()
 edits=[
   ('static CBP2025 bp;','static CBP2025 bp;\n#include "arbitration.h"'),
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
 (d/'arbitration.cc').write_text(src)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-Itemp/hidden_source',d/'arbitration.cc','-lz','-llzma','-lzstd','-o','temp/arbitration_run'],check=True)
def run():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--label',required=True);p.add_argument('--match',default='.')
 p.add_argument('--reuse',action='store_true')
 a=p.parse_args()
 if not a.reuse:build_arbitration()
 for ds in a.datasets:
  with open(f'arbitration-{a.label}-{ds}.csv','w') as fp:
   print(','.join(fields),file=fp)
   for case,path,width,count,*_ in series(ds):
     if not re.search(a.match,case):continue
     cmd=['temp/arbitration_run',path,width,count,case,4096,64,1<<63,2,-1,0,0,-1,-1,0]
     r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
     if r.returncode:raise ValueError((cmd,r.stderr[-1300:]))
     y=r.stdout.strip().split(',')
     records=[l.split(',')[1:] for l in r.stderr.splitlines() if l.startswith('SLOT,')]
     assert len(records)==168
     totals=[0]*14
     for z in records:
        v=dict(zip(fields[1:],map(int,z[1:])))
        assert len(z)==len(fields) and v['wrong']>=v['redirect']
        if not v['base']:totals[v['pick']]+=v['wrong']
        print(*z,sep=',',file=fp)
     print(ds,case,*totals,flush=True)
     fp.flush()
if __name__=='__main__':run()
