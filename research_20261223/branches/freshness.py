from ticket_pressure import *
from ng_source import patch
def fresh_templates():
 h,source=templates()
 pressure=Path('ticket_pressure.hh').read_text()
 pressure=one(pressure,'bool extra=false;','bool extra=false;unsigned owner_tag[2]={0,0};')
 pressure=one(pressure,'active.push_back(x);','for(int k:{0,1})if(s.bank[k])x.owner_tag[k]=GTAG[s.bank[k]];active.push_back(x);')
 h=one(h,'#include "ticket_pressure.hh"',pressure+'\n#include "freshness.hh"')
 h=one(h,'(mode==2&&(study::current.active&16))','(mode==2&&(study::current.active&16))||(mode==3&&!owner::occupied())')
 source=one(source,'Tagepred (PCBR, hist_to_use);','Tagepred (PCBR, hist_to_use);tickets::owner::compare();')
 src=Path('ticket_pressure.cc').read_text()
 src=one(src,'study::dump();','study::dump();owner::print();')
 src=one(src,'for(int style:{0,1,2})for(int width:{64,128})','for(int style:{0,1,2})for(int width:{128})')
 src=one(src,'for(int mode:{0,1,2})','for(int mode:{0,3})')
 return h,source,src
def build_fresh():
 d=ROOT/'temp/freshness';d.mkdir(exist_ok=True)
 h,source,src=fresh_templates()
 (d/'guard.hh').write_text(h);(d/'seznec_cbp2025.h').write_text(source);(d/'trial.cc').write_text(src)
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-I'+str(d),'-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
keys=fields+'evicted priorlower replaced newtag mainbank more prediction confidence authority altdir bindiff'.split()
def run_fresh():
 d=build_fresh()
 refs={(r['case'],r['style']):r for r in csv.DictReader(open('ticket_pressure.csv'))if r['width']=='128'}
 with open('freshness.csv','w')as f:
   out=csv.DictWriter(f,fieldnames=keys);out.writeheader()
   for row in csv.DictReader(open('../audit/stream_hashes.csv')):
      name=row['trace']
      src=Path(f'../scratch/traces/cbp/{name}.gz')
      st=Path(f'../audit/pip_streams/pip.{name}.policy2.bin')
      assert sha(src)==row['input']and sha(st)==row['sha256']
      r=subprocess.run([d/'trial',src,st,name],capture_output=True,text=True)
      if r.returncode:raise RuntimeError(r.stderr[-1200:])
      records=[dict(zip(keys,line.split(','),strict=True))for line in r.stdout.strip().splitlines()]
      assert len(records)==6
      for z in records:
        if z['mode']=='0':
          ref=refs[name,z['style']]
          assert all(z[k]==ref[k] for k in ('error','digest','model','installed','n'))
        else:assert z['replaced']=='0'
        out.writerow(z)
      f.flush();print(name,flush=True)
if __name__=='__main__':run_fresh()
