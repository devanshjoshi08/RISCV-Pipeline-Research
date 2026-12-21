"""Consume native traces in ascending active sample length. Keep read-only artifacts only."""
import argparse,csv,sys,hashlib,time,subprocess,resource,os
from pathlib import Path
from subprocess import run
root=Path(__file__).resolve().parent
tc=root.parent.parent/'tc'
groups={'old45':'second/inputs','new9':'second/newapps','eight':'second/finalapps','long':'cross/apps'}
def batch():
    manifest={(g,r['program']):r for g,k in groups.items() for r in csv.DictReader((tc/k/'manifest.csv').open())}
    scores=[r for r in csv.DictReader((tc/'cross/route/results.csv').open()) if r['mode']=='raw']
    assert len(scores)==len(manifest)==68
    for r in sorted(scores,key=lambda r:(int(r['retired']),r['program'])):
        m=manifest[r['group'],r['program']]
        assert r['retired']==r['count']==m['instructions']
        yield r,m
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    exe,base,*paths=map(Path,sys.argv[1:])
    assert len(paths)==4
    inputs=dict(zip(groups,paths))
    base.mkdir(exist_ok=True)
    for r,m in batch():
        if not int(r['memory']):continue
        src=inputs[r['group']]
        key=r['program']
        out=base/(key+'.log')
        if out.exists():continue
        for ext in ('trace','hex','rom'):
            assert hashlib.sha256((src/(key+'.'+ext)).read_bytes()).hexdigest()==m[ext+'_sha256']
        ts=time.time()
        q=run([exe.resolve(),(src/(key+'.trace')).resolve(),'+ROM='+str((src/(key+'.hex')).resolve())],capture_output=True,text=True)
        if q.returncode:
            print(q.returncode,key,q.stdout[-700:],q.stderr[-700:],flush=True)
            raise SystemExit(1)
        rows=q.stdout.splitlines()
        obs=[s for s in rows if s.startswith('OBS ')]
        assert len(obs)==1
        for k,v in [pair.split('=') for pair in obs[0].split()[1:]]:
            assert r[k]==v,(r,k,v)
        assert sum(s.startswith('MATCH ') for s in rows)==int(r['memory'])
        out.write_text(q.stdout)
        print(key,r['memory'],round(time.time()-ts,1),flush=True)
