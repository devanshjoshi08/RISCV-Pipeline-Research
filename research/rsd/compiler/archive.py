"""Keep full simulator text logs and terminal register dumps together in one archive."""
from pathlib import Path
import hashlib
import sys
import tarfile

if not __debug__:
    raise RuntimeError('Assertions required')
folder, dest = map(Path,sys.argv[1:])
files = sorted(p for p in folder.glob('*/*') if p.name in ('sim.log','reg.out.hex'))
assert len(files)==32
with tarfile.open(dest,'w:xz',preset=4) as t:
    for path in files:
        if path.name=='sim.log':
            assert 'Simulation result: pc_goal' in path.read_text()
        info=t.gettarinfo(str(path),arcname=str(path.relative_to(folder)))
        info.mtime=info.uid=info.gid=0
        info.uname=info.gname=''
        with path.open('rb') as f:
            t.addfile(info,f)
with tarfile.open(dest,'r:xz') as t:
    assert len(t.getmembers())==32
    for path in files:
        assert t.extractfile(str(path.relative_to(folder))).read()==path.read_bytes()
print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
