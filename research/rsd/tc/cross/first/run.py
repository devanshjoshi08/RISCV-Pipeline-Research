"""Only simulate arms in which a baseline mismatch occurred."""
import csv,hashlib,resource,subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from run import manifest
def jobs():
    rows=list(csv.DictReader((here.parent/'probe/first.csv').open()))
    assert len(rows)==55
    for r in rows:
        for mask in ([0,1,2,3] if r['program']=='rectpack' else [3]):yield r,mask
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    dest=Path(sys.argv[2])
    dest.mkdir()
    data=dict(zip(('old45','new9','eight'),map(Path,sys.argv[3:6])))
    for g,path in data.items():
        for r in manifest(g):
            for ext in ('hex','trace'):
                assert hashlib.sha256((path/(r['program']+'.'+ext)).read_bytes()).hexdigest()==r[ext+'_sha256']
    def run_trial(item):
        r,mask=item
        p=r['program']
        name=p+'_'+r['mode']+'_'+str(mask)+'.log'
        d=data[r['group']]
        cmd=[str(Path(sys.argv[1])/'obj_dir/VTop'),d/(p+'.trace'),'+ROM='+str(d/(p+'.hex')),
             '+loop_rule=1','+when='+r['cycle'],'+change='+str(mask)]
        if r['mode']=='literalE':cmd.append('+tc_local')
        with (dest/name).open('xb') as output:
            status=subprocess.run(cmd,stdout=output,stderr=subprocess.STDOUT,timeout=900)
        print(name,status.returncode,flush=True)
        return status.returncode!=0
    with ThreadPoolExecutor(3) as pool:failures=sum(pool.map(run_trial,jobs()))
    assert not failures
