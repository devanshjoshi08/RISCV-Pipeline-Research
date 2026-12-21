"""Generate a study executable with the frozen E28 tables at three capacities."""
import subprocess,sys
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
out=Path(sys.argv[1]).resolve()
out.mkdir()
subprocess.run([sys.executable,'-B',repo/'e28/generate.py',out/'capacity.hpp'],check=True)
s=(repo/'e28/study.cpp').read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change('#include "capacity.hpp"','#include "capacity.hpp"\n#include "union.hpp"')
change('    if(mode==31)return saturating.next(h,y);','''    static const PhaseUnion p12(30,22,4096),u5(30,22,0x3e),u12(30,22,0x1ffe);
    if(mode==38)return p12.next(h,y);
    if(mode==39){
        const U next=p12.next(h,y);
        return p12.full(next)?((p12.decode(next)) | (next&(1u<<29))):next;
    }
    if(mode==40)return u5.next(h,y);
    if(mode==41)return u12.next(h,y);
    if(mode==31)return saturating.next(h,y);''')
change('30,31,32,35,37','30,31,32,35,37,38,39,40,41')
(out/'region.cpp').write_text(s)
subprocess.run(['c++','-O3','-std=c++17','-Werror','-Wall','-I',repo/'e28','-I',repo/'tc/theory',out/'region.cpp','-o',out/'region'],check=True)
for kind,folder in zip(('middle','earliest','latest'),sys.argv[2:],strict=True):
    files=sorted(Path(folder).glob('*.br'))
    assert len(files)=={'middle':57,'earliest':20,'latest':18}[kind]
    with (out/(kind+'.csv')).open('w') as f:
        subprocess.run([out/'region','500000',*files],stdout=f,check=True)
