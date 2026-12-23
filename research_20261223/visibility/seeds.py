"""Independent one-row recovery test in CBP2016. Extends the visibility driver."""
import os,sys,subprocess,hashlib,run
from pathlib import Path
from build import D,W,root
def compile():
    wd=W/'seeds';wd.mkdir(exist_ok=True)
    ref=(W/'ext/ref.h').read_text()
    assert ref.count('btable[i].pred = 0;')==1
    ref=ref.replace('btable[i].pred = 0;', '''static const bool positive_prior=std::getenv("WEAK_T");
                btable[i].pred = positive_prior;''')
    ref=ref.replace('btable[i].hyst = initial;', 'btable[i].hyst = positive_prior?0:initial;')
    (wd/'ref.h').write_text(ref)
    src=(D/'probe.cc').read_text().replace('../memory/cbp.h','memory/cbp.h').replace('../branches/refbp.h','branches/refbp.h')
    def patch(a,b):
        nonlocal src
        assert src.count(a)==1,a
        src=src.replace(a,b)
    patch('#include "branches/refbp.h"', '#include "branches/refbp.h"\n#include "eligible/seed.hh"')
    patch('HIT_RAW,COUNT','HIT_RAW,QUICK,QUICK_BIM,QUICK_WEAK,QUICK_NONE,FORCE,QUICK_MATCH,WEAK,COUNT')
    patch('       if(recover && mode==BASE){','''       if(recover&&mode>=QUICK){
           auto s=brief::capture(bp);
           if(getenv("CHECK_TAG"))brief::check(bp,e.pc<<2,s);
           brief::repair(bp,e.pc<<2,s,mode-QUICK,e.n>=first);
           continue;
       }
       if(recover && mode==BASE){''')
    patch('    cout<<n<<', '''    auto &z=brief::stats;if(mode>=QUICK)assert(z.total==targets);
    if(mode>=QUICK)allocs=z.write;
    cout<<n<<''')
    patch('vis::bp.setup();Seed=seed_key;', '''vis::bp.setup();Seed=seed_key;
 assert(btable[0].pred==int(!!getenv("WEAK_T")));
 assert(btable[0].hyst==int(!getenv("WEAK_T")&&!getenv("STRONG_NT")));''')
    (wd/'probe.cc').write_text(src)
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-Deval_reference','-DTRACK_RANDOM','-I'+str(wd),'-I'+str(root),'-I'+str(root/'stability'),'-I'+home+'/include',wd/'probe.cc','-L'+home+'/lib','-lz','-o',wd/'probe'],check=True)
    print(*(hashlib.sha256(p.read_bytes()).hexdigest()for p in (wd/'probe.cc',wd/'ref.h',wd/'probe')),flush=True)
if __name__=='__main__':
    if 'build'in sys.argv:compile()
    else:
        a=run.args()
        assert not a.ext and (not os.getenv('WEAK_T')or 'weak'in a.tag)
        run.labels=run.labels[:14]+'short short_bim short_weak short_zero force short_match weak'.split()
        run.exe=W/'seeds/probe'
        a.short=True
        run.simulate(a)
