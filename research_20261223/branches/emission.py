from metadata import one,adjust,fresh,stage,ROOT,series
from pathlib import Path
import argparse,os,csv,subprocess
fields='case rule boundary total ng enabled hot changed raw high wins losses net positive best pc'.split()
def build():
 d=ROOT/'temp/marks';d.mkdir(exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 s=Path('ng.cc').read_text()
 for a,b in [('static CBP2025 ng_reference;','#include "emission.hh"\nstatic CBP2025 ng_reference;'),
   ('gate::mode=mode;', 'marks::trial.init(first,atoi(getenv("MARKS_GAP")));gate::mode=mode;'),
   ('    ng_reference.history_update(', '    marks::trial.predict(e,pred,HitBank,TAGECONF,tage_pred,predTSC);ng_reference.history_update('),
   (' printf("%s,',' marks::trial.emit(name);printf("%s,')]:s=one(s,a,b)
 (d/'trial.cc').write_text(s)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-O3','-fwrapv','-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
def cases(extended):
 for name in ('int_1_0',):
   yield name,Path('../scratch/traces/cbp')/(name+'.gz'),0,2400000,400000,'9f141fba0cab536e'
 for ds in ('spec26','gtrace_v2','cbp0_0','server','spec'):
   refs={r['trace']:r['digest']for r in csv.DictReader(open('fold-P-'+ds+'.csv'))if r['mode']=='0'}
   for name,path,width,count,_,_,first in series(ds):
      if not extended and name not in refs:continue
      if extended and (name in refs or ds=='spec'):continue
      yield name,path,width,count,first,refs.get(name,None)
def main():
 p=argparse.ArgumentParser();p.add_argument('--label',default='P');p.add_argument('--extended',action='store_true')
 p.add_argument('--gap',type=int,default=64);args=p.parse_args();d=build()
 site=Path('emission_'+args.label+'_sites.csv');site.write_text('case,pc,boundary,n,error,standard,single,serial,state,pulse,mix,wide\n')
 with open('emission_'+args.label+'.csv','w')as f:
    out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
    for name,path,width,count,first,ref in cases(args.extended):
       cmd=[d/'trial',path,name,*map(str,[width,count,first,1,64,2 if width else 0,-1,0])]
       r=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'MARKS_PATH':str(site),'MARKS_GAP':str(args.gap)})
       if r.returncode:raise RuntimeError(r.stderr[-1000:])
       lines=r.stdout.strip().splitlines();ng=lines.pop().split(',')
       if ref:assert ng[-1]==ref
       records=[dict(zip(fields,line.split(',')[1:],strict=True))for line in lines]
       assert len(records)==7 and all(z['ng']==ng[7] and z['total']==ng[5]for z in records)
       out.writerows(records);f.flush()
       print(name,ng[7],*[z['net']for z in records],flush=True)
if __name__=='__main__':main()
