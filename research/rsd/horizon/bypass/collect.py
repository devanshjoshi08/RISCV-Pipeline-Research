"""Relink only the retirement observer, retaining the original Verilated core."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,hashlib,subprocess,os,json,tempfile,resource
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[1]/'tc/cross'))
from run import manifest
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    model,dest,*dirs=[Path(p).resolve() for p in sys.argv[1:]]
    assert len(dirs)==4
    dest.mkdir()
    subprocess.run([sys.executable,'-B',d.parent/'timeliness/build.py',model,dest],check=True)
    inputs=[(meta,path) for g,path in zip(['old45','new9','eight','long'],dirs) for meta in manifest(g)]
    assert len(inputs)==68
    def run(item):
        meta,path=item
        name=meta['program']
        for ext in ('trace','hex'):
            assert hashlib.sha256((path/(name+'.'+ext)).read_bytes()).hexdigest()==meta[ext+'_sha256']
        with (dest/(name+'.log')).open('xb') as f:
            subprocess.run([dest/'observe',path/(name+'.trace'),'+ROM='+str(path/(name+'.hex')),'+loop_rule=1','+window=0'],stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,TIMING=str(dest/(name+".bin"))),timeout=600,check=True)
        print(name,flush=True)
    with ThreadPoolExecutor(int(os.getenv('JOBS','4'))) as pool:list(pool.map(run,inputs))
