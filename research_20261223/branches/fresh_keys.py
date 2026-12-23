from freshness import *
def build_keys():
 d=ROOT/'temp/fresh_keys';d.mkdir(exist_ok=True)
 h,source,src=fresh_templates()
 h='''namespace prng{
inline int seed=-1,phase=0,placed=0;
inline unsigned uid=0;
inline uint32_t sample(unsigned site,unsigned lane){
    u64 x=(u64(uid)<<20)|(phase<<16)|(site<<10)|lane;
    return scramble(x^scramble(u64(seed)+0x7bd6c90d2aULL));
}
}
'''+h
 source=one(source,'NA++;','prng::placed=i;NA++;')
 source=source.split('MYRANDOM ()')
 lanes='0 i i 0 0 0 0 0 i i*2+j prng::placed prng::placed prng::placed i*2+j i*2+j 0 0 0'.split()
 assert len(source)==len(lanes)+2
 source=source[0]+'MYRANDOM ()'+source[1]+''.join(f'(prng::seed<0?MYRANDOM ():prng::sample({i},{lane}))'+txt for i,(lane,txt)in enumerate(zip(lanes,source[2:],strict=True)))
 src=one(src,'tickets::begin(i,','prng::phase=2;prng::uid=i;tickets::begin(i,')
 src=one(src,'int p=ng.predict','prng::phase=0;prng::uid=i;int p=ng.predict')
 src=one(src,'ng.history_update','prng::phase=1;ng.history_update')
 src=one(src,'for(int style:{0,1,2})','for(int style:{0,1})')
 src=one(src,'for(int mode:{0,3})','for(int seed:{-1,0,1})for(int mode:{0,3,4})')
 src=one(src,'auto pid=fork();','prng::seed=seed;auto pid=fork();')
 src=one(src,'study::dump();','study::dump();printf(",%d",prng::seed);')
 (d/'guard.hh').write_text(h);(d/'seznec_cbp2025.h').write_text(source);(d/'trial.cc').write_text(src)
 (d/'LICENSE').write_bytes((stage/'LICENSE').read_bytes())
 p=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-I'+str(d),'-I'+p+'/include','-L'+p+'/lib','-I.',d/'trial.cc','-lz','-llzma','-lzstd','-o',d/'trial'],check=True)
 return d
def run():
 d=build_keys();header=fields+['seed']+keys[len(fields):]
 refs={(r['case'],r['style'],r['mode']):r for r in csv.DictReader(open('freshness.csv'))}
 with open('fresh_keys.csv','w')as f:
   out=csv.DictWriter(f,fieldnames=header);out.writeheader()
   for row in csv.DictReader(open('../audit/stream_hashes.csv')):
      name=row['trace']
      src=Path(f'../scratch/traces/cbp/{name}.gz')
      st=Path(f'../audit/pip_streams/pip.{name}.policy2.bin')
      assert sha(src)==row['input']and sha(st)==row['sha256']
      r=subprocess.run([d/'trial',src,st,name],capture_output=True,text=True)
      if r.returncode:raise RuntimeError(r.stderr[-1200:])
      records=[dict(zip(header,line.split(','),strict=True))for line in r.stdout.strip().splitlines()]
      assert len(records)==18
      for z in records:
        if z['seed']=='-1'and z['mode']!='4':
          ref=refs[name,z['style'],z['mode']]
          assert all(z[k]==ref[k] for k in keys)
        out.writerow(z)
      f.flush();print(name,flush=True)
if __name__=='__main__':run()
