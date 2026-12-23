from pathlib import Path
import os,subprocess,tempfile,hashlib,sys
here=Path(__file__).resolve().parent
assert hashlib.sha256((here/'ZSTD_ENDPOINT.md').read_bytes()).hexdigest()==(here/'zstd_endpoint.sha256').read_text().split()[0]
src=(here/'zstd_gate.cc').read_text()
def replace(a,b):
    global src
    assert src.count(a)==1,(a,src.count(a))
    src=src.replace(a,b)
replace('constexpr int n=','const int early=atoi(getenv("EARLY"));\nconstexpr int n=')
replace('release[j-1-depth]>=ren','release[j-1-depth]+1-early>ren')
replace('delay+=release[j-1-depth]+1-ren','delay+=release[j-1-depth]+1-early-ren')
replace('ren=release[j-1-depth]+1;','ren=release[j-1-depth]+1-early;')
replace('release[at-1]<ren','release[at-1]<ren+early')
replace('pending.front().stop<t','pending.front().stop<t+early')
replace('.seq].ret>=t;', '.seq].ret>=t+early;')
replace('domain.select(1);','domain.select(0);')
replace('for(auto pc:proof.pc){auto r=proof.get(pc,false,0);if(r.valid)valid.emplace(pc,r.possible);}', '''set<W> target{0x5cfeb5761757ULL,0x5cfeb5762217ULL,0x5cfeb5795f42ULL,0x5cfeb57a318bULL,0x5cfeb57a31bcULL};
     for(auto pc:proof.pc){
       auto r=proof.get(pc,true,0);
       if(target.erase(pc)){
          assert((r.possible&2)&&proof.state.table[pc].count==2);
          valid.emplace(pc,2);
       }else if(r.valid){
          unsigned candidate=1u<<countr_zero(unsigned(r.possible));
          valid.emplace(pc,candidate);
       }
     }
     assert(target.empty());''')
trace=here.parent/'scratch/traces/spec26_phase2/777.zstd_r.sp1.0-16.zstprefix'
with tempfile.TemporaryDirectory(dir=here)as d:
    p=Path(d)/'endpoint.cc';p.write_text(src);exe=Path(d)/'endpoint'
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Deval_reference','-fwrapv','-I'+home+'/include','-I.','-I../branches','-I../frontier/cross/.stage',p,'-L'+home+'/lib','-llzma','-lzstd','-lz','-o',exe],cwd=here,check=True)
    for early in (0,1):
        env=dict(os.environ,SP_ENGINE='1',WA_CACHE='2',EARLY=str(early))
        out=subprocess.run([exe,trace],env=env,cwd=d,check=True,stdout=subprocess.PIPE,text=True)
        for j,line in enumerate(out.stdout.splitlines()):
            if j==0:
                if not early:print('early,'+line)
            else:print(early,line,sep=',',flush=True)
