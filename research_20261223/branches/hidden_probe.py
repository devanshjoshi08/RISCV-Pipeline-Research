from hidden_run import *
from hidden_slot import adapt
import csv
from pathlib import Path
# selector, ways, BIM policy (none / gate / train), initial U, initial timer, second fallback bank, full probe sampling exponent
cfg={
 'p1':(1,2,1,0,0,0,0),'p2':(2,2,1,0,0,0,0),'p4':(4,2,1,0,0,0,0),'p8':(8,2,1,0,0,0,0),
 'p16':(16,2,1,0,0,0,0),'mix':(-1,2,1,0,0,0,0),'direct':(1,1,1,0,0,0,0),
 'solo':(1,2,0,0,0,0,0),'uncond':(1,2,2,0,0,0,0),'weakU':(1,2,1,1,0,0,0),
 'strong':(1,2,1,0,1,0,0),'next':(1,2,1,0,0,4,0),
 'flip':(0,0,3,0,0,0,0),'force1':(0,0,4,0,0,0,0),'force3':(0,0,5,0,0,0,0),'mark':(0,0,6,0,0,0,0),
 'full32':(0,0,0,0,0,0,5),'plus32':(0,0,1,0,0,0,5),'plus8':(0,0,1,0,0,0,3),
}
choices=['tv_only','nr_skip','bim_restore','assert_low',*cfg]
def build_probe():
 build()
 d=ROOT/'temp/hidden_probe';d.mkdir(exist_ok=True)
 (d/'choices.h').write_text('static constexpr Choice choice[]={'+','.join('{'+','.join(map(str,v))+'}' for v in cfg.values())+'};\n')
 src=Path('hidden.cc').read_text()
 items=[
   ('static CBP2025 bp;', 'static CBP2025 bp;\n#include "hidden_probe.h"'),
   ('struct Trial{','struct Trial{'),
   (' int start;int label=0,mask=255;', ' int start;int label=0,mask=255;rec::Probe rp;'),
   ('    if(!e.hit&&mode==BIM_RESTORE){','    if(rp.run(e,e.n>=start)){}else if(!e.hit&&mode==BIM_RESTORE){'),
   ('   if(mode>=64){','   if(mode>=256){rp.id=mode-256;mode=ASSERT_LOW;}else if(mode>=64){'),
   ('ht::print(name,label,packed);','ht::print(name,label,packed);rp.dump(name,label);'),
   ('Trial t{m+64*profile,delay,bool(packed)};', 'int which=m<4?array<int,4>{22,31,56,63}[m]:256+m-4;Trial t{which,delay,bool(packed)};')]
 for needle,after in items:
   assert src.count(needle)==1,needle
   src=src.replace(needle,after)
 (d/'probe.cc').write_text(adapt(src,d))
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-DCHECK_PROBE','-fwrapv','-O3','-I'+p+'/include','-L'+p+'/lib','-I.','-I'+str(d),'-Itemp/hidden_source',d/'probe.cc','-lz','-llzma','-lzstd','-o','temp/probe'],check=True)
def execute():
 p=argparse.ArgumentParser();p.add_argument('datasets',nargs='+');p.add_argument('--select',nargs='+',default=choices)
 p.add_argument('--label',required=True);p.add_argument('--seed',default=-1,type=int);p.add_argument('--match',default='.')
 p.add_argument('--slot',type=int,default=-1,choices=[-1,0,1,2,3])
 p.add_argument('--reuse',action='store_true');p.add_argument('--size',type=int,default=4096);p.add_argument('--bim',type=int,default=-1)
 a=p.parse_args()
 if not a.reuse:build_probe()
 mask=sum(1<<choices.index(s) for s in a.select)
 for ds in a.datasets:
  with open(f'recovery-{a.label}-{ds}.csv','w') as fp:
    print('case,mode,seed,entries,n,hits,miss,target,ntmiss,tkmiss,tage,hitwrites,misswrites,replays,bim,bimneg,banks,ways,matches,changed,attempt,install,busy,full,reads',file=fp)
    for case,path,width,count,*_ in series(ds):
      if not re.search(a.match,case):continue
      cmd=['temp/probe',path,width,count,case,a.size,64,mask,2,a.seed,0,0,-1,a.bim,0,a.slot]
      r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
      if r.returncode:raise ValueError((cmd,r.stderr[-1400:]))
      lines=[l.split(',') for l in r.stdout.strip().splitlines()]
      assert len(lines)==len(a.select)
      def get(tag):
         rows=[l.split(',') for l in r.stderr.splitlines() if l.startswith(tag+',')]
         assert len(rows)==len(lines)
         return {z[2]:list(map(int,z[3:])) for z in rows}
      cal,route,rec=get('CAL'),get('ROUTE'),get('REC')
      for z in lines:
         k=z[2];m=int(k);name=modes[m] if m<256 else list(cfg)[m-256]
         assert name in a.select
         if m>=256:assert int(z[13])==rec[k][0]
         print(case,name,a.seed,z[1],z[5],z[11],z[12],z[13],z[15],z[16],cal[k][4],route[k][6],route[k][12],*rec[k],sep=',',file=fp)
      fp.flush();print(ds,case,*[l[12] for l in lines],flush=True)
if __name__=='__main__':execute()
