"""Make a separate simulator build, retaining native provenance and every original object."""
import sys,subprocess,shutil,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
old,new=map(lambda p:Path(p).resolve(),sys.argv[1:])
shutil.copytree(old,new)
path=new/'lib/resource_schedule.cc'
s=path.read_text()
start=s.index('   uint64_t old_depth;')
end=s.index('   delete[] old;',start)
assert 'sched[i] = old[i]' in s[start:end]
s=s[:start]+"""   const uint64_t old_depth = depth;
   uint64_t *old = sched;
   assert(depth!=0 && (depth & (depth-1))==0);
   while(depth<new_depth)depth*=2;
   sched = new uint64_t[depth]();
   for(uint64_t offset=0;offset<old_depth;offset++){
      const uint64_t absolute=base_cycle+offset;
      sched[MOD_S(absolute,depth)] = old[MOD_S(absolute,old_depth)];
   }
"""+s[end:]
path.write_text(s)
assert 'DEPTH_INCREMENT 256' in (new/'lib/resource_schedule.h').read_text()
with (new/'rebuild.log').open('wb') as f:
    subprocess.run(['make','-C','lib','-B','-j2'],cwd=new,stdout=f,stderr=subprocess.STDOUT,check=True)
    subprocess.run(['c++','-std=c++17','-O3','cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o','test'],cwd=new,stdout=f,stderr=subprocess.STDOUT,check=True)
print('Schedule',hashlib.sha256(path.read_bytes()).hexdigest())
