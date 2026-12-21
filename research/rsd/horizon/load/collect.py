"""Relink only the retirement observer, retaining the original Verilated core."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,hashlib,subprocess,os,json,tempfile,resource
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[1]/'tc/cross'))
from run import manifest
def link(src,work):
    obj=src/'obj_dir'
    ver=Path((obj/'VTop.mk').read_text().split('VERILATOR_ROOT = ',1)[1].splitlines()[0])/'include'
    orig=(src/'sim/study.cpp').read_text()
    assert hashlib.sha256(orig.encode()).hexdigest()=='18e6634df3a1dcac3bc255ae10a0ade7a535cc497c8c13ffc81fccc3894c8fb7'
    marker='        ++cond;'
    assert orig.count(marker)==1
    (work/'observe.cpp').write_text(orig.replace(marker, marker+'\n        if(taken!=int(bool(q.flags&2u)))std::printf("MISS %u %u %u\\n",at,pc,cycles);'))
    cmd=['c++','-O1','-std=c++17','-I',obj,'-I',ver,'-I',ver/'vltstd',work/'observe.cpp',obj/'verilated.o',obj/'verilated_dpi.o',obj/'verilated_threads.o',obj/'VTop__ALL.a','-pthread','-o',work/'observe']
    if sys.platform=='darwin':cmd+=['-Wl,-U,__Z15vl_time_stamp64v,-U,__Z13sc_time_stampv,-U,_vlog_startup_routines']
    subprocess.run(cmd,check=True,cwd=work)
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    model,dest,*dirs=[Path(p).resolve() for p in sys.argv[1:]]
    assert len(dirs)==4
    dest.mkdir()
    link(model,dest)
    inputs=[(meta,path) for g,path in zip(['old45','new9','eight','long'],dirs) for meta in manifest(g)]
    assert len(inputs)==68
    def run(item):
        meta,path=item
        name=meta['program']
        for ext in ('trace','hex'):
            assert hashlib.sha256((path/(name+'.'+ext)).read_bytes()).hexdigest()==meta[ext+'_sha256']
        with (dest/(name+'.log')).open('xb') as f:
            subprocess.run([dest/'observe',path/(name+'.trace'),'+ROM='+str(path/(name+'.hex')),'+loop_rule=1','+window=0'],stdout=f,stderr=subprocess.STDOUT,timeout=600,check=True)
        print(name,flush=True)
    with ThreadPoolExecutor(int(os.getenv('JOBS','4'))) as pool:list(pool.map(run,inputs))
