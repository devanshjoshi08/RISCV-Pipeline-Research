"""Recheck hidden hits including lower HC identity and confidence.
Keeps original logs reproducible and requires the same NG full digest.
"""
from freshness import *
def run():
 h,source,src=fresh_templates()
 d=ROOT/'temp/fresh_effect';d.mkdir(exist_ok=True)
 guard=Path('freshness.hh').read_text()
 guard=one(guard,'bool low=!hh&&!ah&&mc;','''int level=(h&&abs(2*head+1)>1)?0:(a&&abs(2*alt+1)>1)?1:2;
    int bank=level==2?0:ticket.bank[level];
    bool identity=HCpredBank!=bank||(bank&&HCpredAssoc!=int(ticket.slot[level]&1));
    bool ahc=(abs(2*alt+1)>>1)!=ALTCONF||((abs(2*hc+1)>>1)!=HCCONF);
    bool low=!hh&&!ah&&(mc||identity||ahc);''')
 guard=one(guard,'bindiff+=mp||ma||mc||mh;','bindiff+=mp||ma||mc||mh||identity||ahc;')
 h=one(h,'#include "freshness.hh"',guard)
 src=one(src,'for(int mode:{0,3})','for(int mode:{0})')
 (d/'guard.hh').write_text(h);(d/'seznec_cbp2025.h').write_text(source);(d/'trial.cc').write_text(src)
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-I'+str(d),'-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 refs={(r['case'],r['style']):r for r in csv.DictReader(open('freshness.csv'))if r['mode']=='0'}
 with open('fresh_effect.csv','w')as f:
   out=csv.DictWriter(f,fieldnames=keys);out.writeheader()
   for row in csv.DictReader(open('../audit/stream_hashes.csv')):
      name=row['trace']
      inp=Path(f'../scratch/traces/cbp/{name}.gz')
      st=Path(f'../audit/pip_streams/pip.{name}.policy2.bin')
      assert sha(inp)==row['input']and sha(st)==row['sha256']
      r=subprocess.run([d/'trial',inp,st,name],capture_output=True,text=True)
      if r.returncode:raise RuntimeError(r.stderr[-1200:])
      records=[dict(zip(keys,line.split(','),strict=True))for line in r.stdout.strip().splitlines()]
      assert len(records)==3
      for z in records:
         ref=refs[name,z['style']]
         assert all(z[k]==ref[k]for k in keys if k not in ('replaced','bindiff','more'))
         out.writerow(z)
      f.flush();print(name,flush=True)
if __name__=='__main__':run()
