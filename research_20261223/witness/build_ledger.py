"""Reuse the immutable reference transforms and add an allocation provenance probe."""
from pathlib import Path
import sys,os,subprocess
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'stability'))
from build import S,root,build
W=root/'scratch/witness'
def replace_once(s,x,y):
    assert s.count(x)==1,(x,s.count(x))
    return s.replace(x,y)
def prepare(policy=False):
    W.mkdir(exist_ok=True,parents=True)
    dest=W/('active' if policy else 'record')
    dest.mkdir(exist_ok=True)
    ref=build(instrument=True).parent/'ref.h'
    s=ref.read_text();a=(root/'stability/replay.cc').read_text()
    a=replace_once(a,'#include "../branches/refbp.h"', '#include "ledger.hpp"\n'+('#include "policy.hpp"\n' if policy else '')+'#include "../branches/refbp.h"')
    a=replace_once(a,'    choices.setup();', '    choices.setup();ledger::setup();'+('gate::setup(skip);'if policy else ''))
    a=replace_once(a,'        if(n>=skip){','''        if(bp.HitBank)ledger::fetch(n,bp.HitBank,bp.GI[bp.HitBank],bp.GTAG[bp.HitBank],e.taken,p,bp.tage_pred,bp.LongestMatchPred,bp.alttaken);
        if(n>=skip){''')
    a=replace_once(a,'choices.finish();','choices.finish();ledger::finish();'+('gate::finish();'if policy else ''))
    start=s.index('            bool ALLOC =')
    s=s[:start]+'''            ledger::observe(PC,choices.serial,resolveDir,pred_taken,tage_pred,HitBank,LowConf,GI,GTAG,NOSKIP);
'''+s[start:]
    start=s.index('            if (ALLOC)\n',start);end=s.index('                TICK +=',start)
    u=s[start:end]
    assert u.count('NA++;')==2 and u.count('if (NOSKIP[i])')==2
    u=u.replace('NA++;','NA++;ledger::install(i,GI[i],GTAG[i]);')
    if policy:
        u='            gate::step(ledger::row,ALLOC);\n'+u.replace('if (NOSKIP[i])','if (NOSKIP[i]&&gate::allow(i))')
    s=s[:start]+u+s[end:]
    s=replace_once(s,'            update(PC, resolveDir, pred_taken, nextPC, pred_time_history);','            update(PC, resolveDir, pred_taken, nextPC, pred_time_history);ledger::emit();')
    (dest/'ref.h').write_text(s);(dest/'main.cc').write_text(a)
    home=os.environ.get('HOMEBREW_PREFIX','/opt/homebrew')
    base=[os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-Deval_reference','-DTRACK_RANDOM','-I'+str(dest),'-I'+str(D),'-I'+str(root/'stability'),'-I'+home+'/include']
    subprocess.run([*base,dest/'main.cc','-lz','-o',dest/'replay'],check=True)
    return dest/'replay'
if __name__=='__main__':prepare()
