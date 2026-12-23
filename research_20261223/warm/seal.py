"""Materialize first-pass assignments for newly requested prefetch-only pages."""
from mapping import out,records,sha
from pathlib import Path
from build_warm import F
import csv
def seal(side,case='tango'):
    base=out/('frames_nat_'+side)/(case+'.map')
    mapping={tuple(row[:2]):row[2] for row in (list(map(int,x.split()))for x in base.read_text().splitlines())}
    init=len(mapping)
    for k in ['010','110']:
        for level,page,v,orig,w,t,extra in records('fixed_'+side,case,k):
            assert mapping.setdefault((level,page),v)==v
    assert len(set(mapping.values()))==len(mapping)
    path=out/('sealed_'+side)/(case+'.map')
    path.parent.mkdir(exist_ok=True)
    with path.open('w')as f:
        for k,v in sorted(mapping.items()):print(*k,v,file=f)
    return case,side,init,len(mapping),sha(base),sha(path)
if __name__=='__main__':
    with (F/'sealed_maps.csv').open('w')as f:
        print('case,source,initial,sealed,initial_sha,sealed_sha',file=f)
        for side in 'ab':print(*seal(side),sep=',',file=f)
