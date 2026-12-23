from ng_source import fresh,adjust,stage
from ng_run import series,ROOT,cols
from pathlib import Path
import os,subprocess,csv
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
def rewrite(s):
 s=one(s,'class CBP2025','''#include "metadata.hh"
class CBP2025''')
 start=s.index('  void Tagepred (uint64_t')
 a=s.index('    for (int i = 1; i <= NHIST; i++)',start)
 b=s.index('    alttaken = getbim ();',a)
 block=s[a:b]
 s=s[:start]+'''  void materialize(uint64_t PC,const cbp_hist_t& hist_to_use) {
'''+block+'''  }
'''+s[start:a]+'''    tickets::fast=tickets::attempt(PC,hist_to_use.phist);
    if(!tickets::fast)materialize(PC,hist_to_use);
'''+s[b:]
 k='gtable[i][GGI[j][i] + j].tag == GTAG[i]'
 assert s.count(k)==3
 s=s.replace(k,'tickets::fast?tickets::owns(i,j):('+k+')')
 x='int MaxNALLOC ='
 s=one(s,x,'''if(tickets::fast){
            // The newly computed direction requires real installation
            // candidates. Expand only now, before inspecting any victim.
            tickets::late+=tickets::watch;
            tickets::fast=false;
            materialize(PC,hist_to_use);
        }
        '''+x)
 k='gtable[i][GGI[j][i] + j].tag = GTAG[i];'
 s=one(s,k,'tickets::install();'+k)
 return s
def build():
 d=ROOT/'temp/metadata';d.mkdir(exist_ok=True)
 (d/'seznec_cbp2025.h').write_text(rewrite(adjust(fresh(),'wide')))
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 s=Path('ng.cc').read_text()
 s=one(s,'gate::mode=mode;', 'tickets::mode=mode;gate::mode=mode;')
 s=one(s,'      ng_reference.update(','''      tickets::begin(w.p!=w.y,w.n>=first);
      ng_reference.update(''')
 s=one(s,'w.p,w.next);','w.p,w.next);tickets::finish();')
 s=one(s,'    ng_reference.history_update(','    tickets::capture();ng_reference.history_update(')
 s=one(s,'if(!delay||pred!=e.taken)','if(!delay||(!std::getenv("FIXED")&&pred!=e.taken))')
 s=one(s,'%llx\\n",name','%llx",name')
 s=one(s,'long long)checksum);','''long long)checksum);
 assert(tickets::q.empty());
 using namespace tickets;
 for(auto x:{replayed,stale,ambiguous,late,overlap,none,solo,hit2,weak,tagwrites})printf(",%lu",x);
 printf(",%lx\\n",final_digest());''')
 (d/'test.cc').write_text(s)
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-DUNTOUCHED','-std=c++20','-O3','-fwrapv','-I'+p+'/include','-L'+p+'/lib','-I.',d/'test.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
fields=cols.split(',')+'replayed stale ambiguous late overlap none solo hit2 weak tagwrites model'.split()
def main():
 d=build()
 with open('metadata.csv','w') as f:
    out=csv.DictWriter(f,fieldnames=['fixed']+fields);out.writeheader()
    for ds in ('server','gtrace_v2','spec26','spec','cbp0_0'):
      refs={r['trace']:r for r in csv.DictReader(open('fold-P-'+ds+'.csv')) if int(r['mode'])==0}
      for name,path,width,count,sig,total,first in series(ds):
         if name not in refs:continue
         for delay,fixed in [(64,0),(64,1),(256,1)]:
            cmd=[d/'trial',path,name,*map(str,[width,count,first,3,delay,2 if width else 0,-1,0])]
            env=dict(os.environ);env.pop('FIXED',None)
            if fixed:env['FIXED']='1'
            r=subprocess.run(cmd,capture_output=True,text=True,env=env)
            if r.returncode:raise RuntimeError(r.stderr[-1200:])
            ref,z=(dict(zip(fields,line.split(','),strict=True)) for line in r.stdout.strip().splitlines())
            assert z['changed']=='0' and all(ref[k]==z[k] for k in ('digest','miss','model','tagwrites')),(ref,z)
            if not fixed:assert z['miss']==refs[name]['miss'] and z['digest']==refs[name]["digest"],(z,refs[name])
            assert int(z['replayed'])==sum(int(z[k])for k in ('stale','ambiguous','late'))
            assert int(z['total'])==sum(int(z[k])for k in ('stale','ambiguous','none','solo','hit2'))
            out.writerow({'fixed':fixed,**z});f.flush()
            print(name,fixed,delay,z['replayed'],z['total'],flush=True)
if __name__=='__main__':main()
