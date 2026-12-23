from metadata import one,adjust,fresh,stage,ROOT,series,cols
from pathlib import Path
import argparse,os,subprocess,csv
fields=cols.split(',')+'triggers hits dropped changes hard one span'.split()
def build():
 d=ROOT/'temp/scope';d.mkdir(exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(adjust(fresh(),'wide'))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 s=Path('ng.cc').read_text()
 for a,b in [
   ('static CBP2025 ng_reference;','#include "residue.hh"\n#include "scope.hh"\nstatic CBP2025 ng_reference;'),
   ('gate::mode=mode;','scope::begin(input.ctrl,mode,first);gate::mode=mode;'),
   ('      ng_reference.update(', '      scope::observe(w.id,w.p!=w.y);ng_reference.update('),
   ('    drain(e.n);', '    drain(e.n);scope::before(serial-1,pc);'),
   ('      ng_reference.TrackOtherInst(', '      scope::append(serial-1,pc,target,true);ng_reference.TrackOtherInst('),
   ('    bool pred=ng_reference.predict(serial,0,pc);','''    auto [where,ok]=ng_reference.pred_time_histories.emplace(
         ng_reference.get_unique_inst_id(serial,0),ng_reference.active_hist);
    assert(ok);
    scope::use(where->second,e.n);
    bool pred=ng_reference.predict_using_given_hist(serial,0,pc,where->second,true);
    scope::append(serial-1,pc,target,e.taken);'''),
   ('%llx\\n",name','%llx",name'),
   ('long long)checksum);','''long long)checksum);
 for(long v:{scope::triggers,scope::hits,scope::dropped,scope::changes,scope::strong,scope::one,scope::scope_len})printf(",%ld",v);
 printf("\\n");''')]:
   s=one(s,a,b)
 (d/'trial.cc').write_text(s)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-O3','-fwrapv','-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
def main():
 p=argparse.ArgumentParser();p.add_argument('--modes',default='0123456');p.add_argument('--label',default='P')
 args=p.parse_args()
 d=build()
 with open(f'scope_{args.label}.csv','w')as f:
    out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
    for ds in ('spec26','gtrace_v2','cbp0_0','server','spec'):
       refs={z['trace']:z for z in csv.DictReader(open('fold-P-'+ds+'.csv'))if z['mode']=='0'}
       for name,path,width,count,_,_,first in series(ds):
          if name not in refs:continue
          mask=sum(1<<int(x,16)for x in set(args.modes+'0'))
          cmd=[d/'trial',path,name,*map(str,[width,count,first,mask,64,2 if width else 0,-1,0])]
          r=subprocess.run(cmd,capture_output=True,text=True)
          if r.returncode:raise RuntimeError(r.stderr[-1200:])
          rows=[dict(zip(fields,line.split(','),strict=True))for line in r.stdout.strip().splitlines()]
          assert len(rows)==mask.bit_count()
          for z in rows:
             if int(z['mode'])<=1:assert z['digest']==refs[name]['digest']and z['miss']==refs[name]['miss']
          out.writerows(rows);f.flush();print(name,*[z['miss']for z in rows],flush=True)
if __name__=='__main__':main()
