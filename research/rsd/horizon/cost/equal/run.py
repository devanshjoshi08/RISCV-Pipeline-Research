from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,lzma,json,hashlib,csv,gzip,sys,subprocess
assert __debug__
here=Path(__file__).resolve().parent
src,dst,early,late=[Path(p).resolve() for p in sys.argv[1:]]
dst.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((src/'test').read_bytes())=='bf4eebb919d9a22ce1d8aaf3d62eaa879e79c526a0feb550d3360b294cafbbdc'
logs=json.loads(lzma.decompress((here.parent/'intervention.json.xz').read_bytes()))
def run(task):
    name,mode,trace,schedule,n=task
    out=dst/(name+'_'+str(mode))
    out.mkdir()
    env=dict(os.environ,SCHEDULE=str(schedule),ROUTE=str(mode),TOTAL=str(n))
    with (out/'sim.log').open('wb') as f:
        subprocess.run([src/'test','-E','400000',trace],env=env,cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True)
    print('new',out.name,flush=True)
jobs=[]; meta={}
with ThreadPoolExecutor(2) as pool:
 for r in sorted(csv.DictReader((here.parents[1]/'teacher/inputs.csv').open()),key=lambda r:-int(r['measured'])):
    k,g=r['window'],r['category']
    name=k+'_'+g
    z=bytearray((src/(name+'.schedule')).read_bytes())
    before=sha(z)
    flags=z[16::32]
    old=bytearray(flags)
    n=len(flags);w=int(r['warm'])
    assert max(old)<=7 and n==w+int(r['measured']) and all(not (v&3) for v in old[:w])
    dropped=[0,0]
    for b in range(w,n,4096):
        block=old[b:b+4096]
        lists=[[i for i,v in enumerate(block) if v&m] for m in [1,2]]
        cap=min(map(len,lists))
        assert max(map(len,lists))<=512
        for j,ls in enumerate(lists):
            dropped[j]+=len(ls)-cap
            for i in ls[cap:]:flags[b+i]^=1<<j
    print(name,dropped,flush=True)
    z[16::32]=flags
    schedule=dst/(name+'.schedule');schedule.write_bytes(z)
    trace=(early if k=='a' else late)/(g+'.gz')
    manifest=here.parents[2]/('cbp-time/windows.csv' if k=='a' else 'cbp-later/inputs.csv')
    inp=next(m for m in csv.DictReader(manifest.open()) if m['group']==g)
    assert sha(gzip.decompress(trace.read_bytes()))==inp['record_sha256']
    meta[name]=[before,sha(z),old.hex(),flags.hex()]
    for mode in [1,2]:
        key=name+'_'+str(mode)
        if dropped[mode-1]:
            jobs.append(pool.submit(run,(name,mode,trace,schedule,n)))
        else:
            assert all(not ((a^b)&mode) for a,b in zip(old,flags))
            assert logs[key]==(src/key/'sim.log').read_text()
            (dst/key).mkdir()
            (dst/key/'sim.log').write_text(logs[key])
 (dst/'meta.json').write_text(json.dumps(meta,sort_keys=True))
 for job in jobs:job.result()
