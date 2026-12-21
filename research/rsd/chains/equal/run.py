"""Rebuild only the lane calendar in the previous intervention simulator."""
import csv, gzip, hashlib, json, lzma, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

assert __debug__
d = Path(__file__).resolve().parent
root = d.parents[1]
src, out, early, late = [Path(k).resolve() for k in sys.argv[1:]]
out.mkdir()
stage, build = out/'original', out/'calendar'
stage.mkdir()
for p in src.iterdir():
    if p.suffix in ('.cc','.h'):
        shutil.copy2(p, stage/p.name)
shutil.copytree(src/'lib',stage/'lib',ignore=shutil.ignore_patterns('*.o','*.a'))
def sha(b): return hashlib.sha256(b).hexdigest()
def files(p):
    return {str(k.relative_to(p)): sha(k.read_bytes()) for k in p.rglob('*')
            if k.is_file() and k.suffix not in ('.a','.o','.log') and k.name!='test'}
original = files(stage)
assert original['lib/bp.cc']=='02564510d6d53ead24d10d2448705db0fef09109a438ecf66dc23bf9f93a54b5'
assert original['lib/uarchsim.cc']=='d22afb8663b3d7c1ec4b0ef22bd1f5a87789bc22bd6aa670455197f693868037'
sched = 'lib/resource_schedule.cc'
assert original[sched]=='7a45447d9724fa327cdaac9788937907c94f221e4c86edba321befabb6614356'
subprocess.run([sys.executable,'-B',d.parent/'scheduler/rebuild.py',stage,build],check=True)
updated = files(build)
assert updated[sched]=='9e45f4c20f2af7747d9531484c9abdae26c0690c8bc3181d6c049d1c5e7fd66d'
assert updated == {**original,sched:updated[sched]}
meta = dict(source=sha(json.dumps(original,sort_keys=True).encode()), bp=original['lib/bp.cc'],
            before=original[sched], after=updated[sched], executable=sha((build/'test').read_bytes()),
            inputs={})
_, masks = json.loads(lzma.decompress((root/'horizon/cost/equal/evidence.json.xz').read_bytes()))
def run(task):
    key, route, schedule, trace, n = task
    loc = out/(key+'_'+str(route))
    loc.mkdir()
    with (loc/'sim.log').open('wb') as f:
        subprocess.run([build/'test','-E','400000',trace],cwd=loc,check=True,stdout=f,stderr=subprocess.STDOUT,
                       env=dict(os.environ, SCHEDULE=str(schedule), ROUTE=str(route), TOTAL=str(n)))
    print(loc.name,flush=True)

jobs = []
for key,(old,new,mask) in masks.items():
    cohort, group = key.split('_')
    trace = (early if cohort=='a' else late)/(group+'.gz')
    manifest = root/('cbp-time/windows.csv' if cohort=='a' else 'cbp-later/inputs.csv')
    ref = next(r for r in csv.DictReader(manifest.open()) if r['group']==group)
    digest = sha(gzip.decompress(trace.read_bytes()))
    assert digest == ref['record_sha256']
    buf = bytearray((src/(key+'.schedule')).read_bytes())
    assert sha(buf)==old
    code = bytes.fromhex(mask)
    assert len(buf)==32*len(code)
    buf[16::32] = bytes((f & 4)|(v>>2) for f,v in zip(buf[16::32],code))
    assert sha(buf)==new
    schedule = out/(key+'.schedule')
    schedule.write_bytes(buf)
    meta['inputs'][key] = [digest,new]
    jobs.extend((key,route,schedule,trace,len(code)) for route in (1,2))
(out/'meta.json').write_text(json.dumps(meta,sort_keys=True))
with ThreadPoolExecutor(2) as pool:
    list(pool.map(run,jobs))
