"""Run one cohort from a frozen manifest and a named, checked-in mode file."""
from concurrent.futures import ThreadPoolExecutor
import argparse, csv, hashlib, json, os, resource, subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
inputs={'old45':'second/inputs','new9':'second/newapps','eight':'second/finalapps','long':'cross/apps'}
def manifest(group):
    return list(csv.DictReader((here.parent/inputs[group]/'manifest.csv').open()))
if __name__=='__main__':
    assert __debug__
    p=argparse.ArgumentParser()
    for k in ['build','data','dest','modes']: p.add_argument(k,type=Path)
    p.add_argument('group',choices=inputs.keys())
    p.add_argument('--jobs',type=int,default=4)
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    binary=args.build.resolve()/'obj_dir/VTop'
    modes=json.loads(args.modes.read_text())
    assert modes and binary.is_file()
    rows=manifest(args.group)
    assert len({r['program'] for r in rows})==len(rows)>0
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    args.dest.mkdir(exist_ok=args.resume)
    meta=[hashlib.sha256(f.read_bytes()).hexdigest() for f in (binary,args.modes)]
    record=args.dest/'run.json'
    if record.exists():assert args.resume and json.loads(record.read_text())==meta
    else:record.write_text(json.dumps(meta)+'\n')
    for r in rows:
        name=r['program']
        for ext in ('rom','hex','trace'):
            f=args.data/(name+'.'+ext)
            h=hashlib.sha256()
            with f.open('rb') as src:
                for data in iter(lambda:src.read(1024*1024),b''):h.update(data)
            assert h.hexdigest()==r[ext+'_sha256'],f
        assert b''.join(bytes.fromhex(l)[::-1] for l in (args.data/(name+'.hex')).read_text().splitlines())==(args.data/(name+'.rom')).read_bytes()
    def run(job):
        name,mode=job
        path=args.dest/(name+'_'+mode+'.log')
        if path.exists() and args.resume:
            body=path.read_bytes()
            assert body.count(b'OBS cycles=')==body.count(b' done=1\n')==1 and b'%Error' not in body
            return 0
        flags=modes[mode]
        assert isinstance(flags,list)
        cmd=[binary,args.data/(name+'.trace'),'+ROM='+str(args.data/(name+'.hex'))]+flags
        with path.open('xb') as log:
            ret=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=900)
        print(name,mode,ret.returncode,flush=True)
        return int(ret.returncode!=0)
    jobs=[(r['program'],mode) for r in rows for mode in modes]
    with ThreadPoolExecutor(args.jobs) as workers:
        failures=sum(workers.map(run,jobs))
    print('Finished',len(jobs),'jobs and',failures,'failures')
    if failures:raise SystemExit(1)
