"""Rejoin all frozen traces and timing files. Compile only outside the tree."""
from pathlib import Path
import sys, csv, os, json, hashlib, struct, subprocess, tempfile, lzma, resource
d=Path(__file__).resolve().parent
root=d.parents[1]
assert __debug__ and sys.byteorder=='little'
sys.path.insert(0,str(root/'tc/cross'))
from run import manifest
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
write=sys.argv[1:2]==['--write']
timing,*paths=[Path(v).resolve() for v in sys.argv[1+write:]]
assert len(paths)==4
prior=json.loads(lzma.decompress((d.parent/'rv/evidence.json.xz').read_bytes()))
def digest(p):
    sha=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): sha.update(b)
    return sha.hexdigest()
data={}
with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
    exe=Path(tmp)/'scan'
    subprocess.run(['c++','-Wall','-Wextra','-Werror','-std=c++17','-O3',d/'scan.cc','-o',exe],
                   cwd=tmp,env=dict(os.environ,TMPDIR=tmp),check=True)
    for group,folder in zip(['old45','new9','eight','long'],paths):
        for m in manifest(group):
            prog=m['program']
            t=timing/(prog+'.bin')
            tr=folder/(prog+'.trace')
            assert prog not in data and digest(t)==prior[prog][0] and digest(tr)==m['trace_sha256']
            with tr.open('rb') as f:
                r=subprocess.run([exe,t],cwd=tmp,capture_output=True,stdin=f)
            assert r.returncode==0,(prog,r.stderr)
            fields=[list(map(int,v.split())) for v in r.stderr.decode().splitlines()]
            assert len(fields)==9 and fields[0]==[tr.stat().st_size//24]
            assert len(r.stdout)==56*sum(v[-1] for v in fields[1:6])
            data[prog]=[group,fields,r.stdout.hex()]
        print(group,len(data),flush=True)
assert len(data)==len(prior)==68
p=d/'evidence.json.xz'
if write:p.write_bytes(lzma.compress(json.dumps(data,sort_keys=True).encode(),preset=2))
assert data==json.loads(lzma.decompress(p.read_bytes()))
