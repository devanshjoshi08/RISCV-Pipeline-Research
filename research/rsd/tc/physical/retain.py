"""Retain primary reports and digests only. Keep full technology and layout files in scratch."""
import gzip
import hashlib
from pathlib import Path
import sys

base=Path(sys.argv[1])
dst=Path('reports')
ds=['raw_serial','phase_split','phase12']

def save(name):
    p=base/name
    out=dst/(str(name)+'.gz')
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_bytes(gzip.compress(p.read_bytes(),mtime=0))

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''): h.update(b)
    return h.hexdigest()

for f in ['libs.log','glue.log','phase12.log','annotation.log','vectors.log']: save(f)
with (dst/'inputs.sha256').open('w') as index:
    for d in ds:
        for f in ('mapped.test','audit.log','place.log','fix.log','corners.log','groups.tcl','pins.tcl','global.test','directed.test','links.log'):
            save(d+'/'+f)
        for f in ('rc.log','endpoints.log','unfixed_route.log','net_filter_failure.log','route.log','route.10min','route.timeout','violations.rpt','extract.log','drt.cells.log','drt.fast.log','drt.slow.log','final.test'):
            if (base/d/f).is_file(): save(d+'/'+f)
        for f in ('global.v','fixed_default.spef','pins.tcl','vectors.txt','directed/vectors.txt','fixed.odb','final.v','drt.spef'):
            if (base/d/f).is_file(): print(digest(base/d/f),' '+d+'/'+f,file=index)
