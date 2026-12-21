"""Post hoc P12 challenge. Run in a separate copy of the original pinned harness."""
import sys,subprocess,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
src,dst,out,a,b=[Path(p).resolve() for p in sys.argv[1:]]
assert __debug__
shutil.copytree(src,dst)
for file,vars in [('word.hpp',['a']),('cbp2016_tage_sc_l.h',['h','tc_raw'])]:
    p=dst/file
    s=p.read_text()
    for var in vars:
        old=f'({var}&3)*0x5555555555ull'
        assert s.count(old)==1
        s=s.replace(old,f'((({var}&4095ull)*0x1001001001ull)&0xffffffffffull)')
    p.write_text(s)
for flags,name in [(['-O3'],'measure'),(['-O2','-fsanitize=undefined','-fno-sanitize-recover=all'],'sanitize')]:
    subprocess.run(['c++','-std=c++17',*flags,'cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o',name],cwd=dst,check=True)
sys.argv=[__file__,str(dst),str(out),str(a),str(b)]
code=(here/'run.py').read_text().replace('(-1,0,1,2,3)','(1,2)').replace('==60','==24')
exec(compile(code,'run.py','exec'))
