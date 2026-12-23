from metadata import one,rewrite,ROOT,fresh,adjust,stage
from pathlib import Path
import os,subprocess,csv,hashlib
def templates():
 source=rewrite(adjust(fresh(),'wide'))
 source=one(source,'#include "metadata.hh"','#include "guard.hh"')
 move='gtable[i][IREP[j]].tag=   gtable[i][GGI[j][i] + j].tag ;'
 source=one(source,move,'tickets::study::write(IREP[j],gtable[i][GGI[j][i]+j].tag,true);'+move)
 source=one(source,'tickets::install();','tickets::study::write(GGI[j][i]+j,GTAG[i],false);tickets::install();')
 source=one(source,'if(tickets::fast){','tickets::study::alloc=true;if(tickets::fast){')
 h=Path('metadata.hh').read_text()
 for a,b in [
    ('inline void capture(){','#include "ticket_pressure.hh"\ninline void capture(u64 uid){'),
    ('q.push_back(s);','q.push_back(s);study::predict(uid,s);'),
    ('inline void begin(bool bad,bool roi){','inline void begin(u64 uid,bool bad,bool roi){'),
    ('ticket=q.front();q.pop_front();','int idx=study::select(uid);ticket=q[idx];q.erase(q.begin()+idx);'),
    ('assert(ticket.dirty==(epoch!=ticket.epoch));','assert(ticket.dirty==(epoch!=ticket.epoch));assert(ticket.dirty==bool(study::current.active&1));'),
    ('inline void finish(){','inline void finish(){\n  study::end();'),
    ('if(ticket.dirty){','if((mode==1&&ticket.dirty)||(mode==2&&(study::current.active&16))){'),
    ('if(nweak==2){','if(nweak==2&&study::current.extra){')]:
    h=one(h,a,b)
 return h,source
def build():
 d=ROOT/'temp/ticket_pressure';d.mkdir(exist_ok=True)
 h,source=templates()
 (d/'guard.hh').write_text(h);(d/'seznec_cbp2025.h').write_text(source)
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-I'+str(d),'-I'+p+'/include','-L'+p+'/lib','-I.','ticket_pressure.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
fields='case style width mode n error ooo occup maxq stall redir digest model full stale ambiguous alloc shared installed weak extra writes moved owner'.split()+[f'{k}{i}'for i in (0,1,2,3,4,6,8,24)for k in ('full','dirty','share')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 d=build()
 with open('ticket_pressure.csv','w')as f:
   out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
   for row in csv.DictReader(open('../audit/stream_hashes.csv')):
      name=row['trace']
      src=Path(f'../scratch/traces/cbp/{name}.gz')
      st=Path(f'../audit/pip_streams/pip.{name}.policy2.bin')
      assert sha(src)==row['input'] and sha(st)==row['sha256']
      r=subprocess.run([d/'trial',src,st,name],capture_output=True,text=True)
      if r.returncode:raise RuntimeError(r.stderr[-1200:])
      rows=[dict(zip(fields,line.split(','),strict=True)) for line in r.stdout.strip().splitlines()]
      assert len(rows)==15
      for i in range(0,len(rows),3):
         ref,a,b=rows[i:i+3]
         for z,k in [(a,'0'),(b,'4')]:
            assert ref['n']==row['roi_branches']
            assert all(z[key]==ref[key]for key in fields if key not in ('mode','full','stale','ambiguous','alloc','shared')),(z,ref)
            assert z['full']==z['full'+k]and z['shared']==z['share'+k]and z['stale']==z['dirty'+k],z
         out.writerow(a)
      f.flush();print(name,flush=True)
if __name__=='__main__':main()
