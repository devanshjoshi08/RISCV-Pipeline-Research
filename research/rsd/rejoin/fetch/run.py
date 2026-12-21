"""Passively relink and run all 68 paired matched images, in external scratch."""
from pathlib import Path
import hashlib, os, sys, resource, subprocess, concurrent.futures
d=Path(__file__).resolve().parent
root=d.parents[1]
sys.path.insert(0,str(root/'tc/cross'))
from run import manifest
assert __debug__
build,work,baseline,*inputs=[Path(p).resolve() for p in sys.argv[1:]]
assert len(inputs)==4
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
work.mkdir()
subprocess.run([sys.executable,'-B',d/'build.py',build,work],check=True)
tasks=[]
for group,folder in zip(('old45','new9','eight','long'),inputs):
    for item in manifest(group):
        tasks.append((item,folder))
assert len(tasks)==68
def launch(task):
    m,folder=task
    p=m['program']
    trace,rom=(folder/(p+e) for e in ('.trace','.hex'))
    for a,k in [(trace,'trace_sha256'),(rom,'hex_sha256')]:
        assert hashlib.sha256(a.read_bytes()).hexdigest()==m[k]
    f=work/(p+'.log')
    with f.open('wb') as stream:
        a=subprocess.run([work/'observe',trace,'+ROM='+str(rom),'+loop_rule=1','+window=0'],
                         cwd=work,env=dict(os.environ,REJOIN=str(work/(p+'.out'))),
                         stdout=stream,stderr=subprocess.PIPE)
    if a.returncode or f.read_bytes()!=(baseline/(p+'.log')).read_bytes():
        print('FAIL',p,a.returncode,a.stderr,flush=True)
        return False
    print(p,flush=True)
    return True
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    status=list(pool.map(launch,sorted(tasks,key=lambda q:-int(q[0]['instructions']))))
assert all(status)
