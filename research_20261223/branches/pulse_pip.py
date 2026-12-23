"""Passive correction of fixed-cracking official PIP streams; only previously resolved labels.
Program-order score training is delayed to max(older execute cycles)+2. No Lookahead."""
from pulse_run import alter,fields,modes,ROOT,one
import os,subprocess,hashlib,csv
from pathlib import Path
def build(site='pulse_pip',change=alter):
 d=ROOT/'temp'/site;d.mkdir(exist_ok=True)
 s=change()
 s=one(s,'void predict(const Control&e,bool base,int hit,int conf,bool tage,bool tsc){','void predict(const Control&e,bool base,int hit,int conf,bool tage,bool tsc,int execute,int fetch){')
 s=one(s,'retire(e.n);ord++;','retire(fetch);ord++;')
 s=one(s,'q.front().n+64<=t','q.front().n+2<=t')
 s=one(s,'x.n=e.n;','x.n=execute;')
 (d/'marks.hh').write_text(s)
 (d/'trial.cc').write_text(r'''#include "branch_io.h"
#include "marks.hh"
struct Item{u64 pc;u32 f,x,m,flags;};
static_assert(sizeof(Item)==24);
int main(int argc,char**argv){
 assert(argc==3);
 ifstream in(argv[1],ios::binary);assert(in);
 marks::trial.init(400000,64);
 Item a{};u32 last=0,t=0;
 while(in.read((char*)&a,sizeof(a))){
   assert(a.m>last&&a.f>=t&&a.x>=a.f);last=a.m;t=a.f;
   bool pred=a.flags&2;
   marks::trial.predict(Control{a.pc,0,int(a.m)-1,COND,bool(a.flags&1)},pred,0,0,pred,pred,int(a.x),int(a.f));
 }
 assert(in.eof());marks::trial.emit(argv[2]);
}
''')
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
def run(prefix='pulse_pip',variants=modes,change=alter):
 d=build(prefix,change)
 site=Path(prefix+'_sites.csv');site.write_text('case,pc,boundary,n,error,'+','.join(variants)+'\n')
 with open(prefix+'.csv','w')as f:
    out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
    for item in csv.DictReader(open('../audit/stream_hashes.csv')):
       name=item['trace'];path=Path('../audit/pip_streams')/('pip.'+name+'.policy2.bin')
       assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
       r=subprocess.run([d/'trial',path,name],capture_output=True,text=True,env={**os.environ,'MARKS_PATH':str(site)})
       if r.returncode:raise RuntimeError(r.stderr)
       records=[dict(zip(fields,line.split(',')[1:],strict=True))for line in r.stdout.strip().splitlines()]
       assert len(records)==len(variants) and all(z['ng']==item['roi_errors'] and z['total']==item['roi_branches'] for z in records)
       out.writerows(records);f.flush()
       print(name,item['roi_errors'],*[z['net']for z in records],flush=True)
if __name__=='__main__':run()
