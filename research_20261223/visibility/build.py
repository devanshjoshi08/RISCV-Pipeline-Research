"""Make a new diagnostic copy of the pinned reference. Preserve source and other builds."""
from pathlib import Path
import os,sys,hashlib,subprocess
D=Path(__file__).resolve().parent
root=D.parent
W=root/'scratch/visibility'
S=root/'scratch/stability/instrument/ref.h'
def build():
    W.mkdir(exist_ok=True,parents=True)
    if not S.exists():
        sys.path.insert(0,str(root/'stability'))
        import importlib.util
        spec=importlib.util.spec_from_file_location("make_ref",root/'stability/build.py')
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.build(instrument=True)
    src=S.read_text()
    def patch(old,new):
        nonlocal src
        assert src.count(old)==1,(old,src.count(old))
        src=src.replace(old,new)
    # Preserve the definition and storage of the loop helper, but take it off the path.
    assert src.count('#ifdef LOOPPREDICTOR')==8
    for marker in ['predloop = getloop','// only for conditional branch','if(pred_taken != resolveDir)  // incorrect loophhist']:
        idx=src.index(marker)
        k=src.rindex('#ifdef LOOPPREDICTOR',0,idx)
        assert idx-k<80
        src=src[:k]+src[k:].replace('#ifdef LOOPPREDICTOR','#if 0',1)
    patch('            int T = ((PC ^', '            if (!vis::advance_global) return;\n            int T = ((PC ^')
    idx=src.index('void HistoryUpdate (')
    a=src[:idx]; b=src[idx:]
    u=b.index('            if (!vis::advance_global)')
    assert b[:u].count('if (brtype & 1)')==3
    # Only the local SC histories are gated here. The first check encodes branch kind.
    b=b[:u].replace('if (brtype & 1)','if (vis::advance_local && (brtype & 1))').replace('if (vis::advance_local && (brtype & 1))','if (brtype & 1)',1)+b[u:]
    src=a+b
    patch('            bool SCPRED = (LSUM >= 0);\n            if (pred_inter != SCPRED)',
          '            if (vis::learn_sc && (!vis::need_provider || HitBank > 0)) {\n            bool SCPRED = (LSUM >= 0);\n            if (pred_inter != SCPRED)')
    patch('            }\n#endif\n\n            //TAGE UPDATE',
          '''            }
            }
#endif
            if(vis::alloc_tage) pred_taken=tage_pred;
            //TAGE UPDATE''')
    patch('            if (ALLOC)\n            {','''            if(vis::count_alloc) vis::allocs += ALLOC;
            if (ALLOC)
            {''')
    (W/'ref.h').write_text(src)
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cmd=[os.getenv('CXX','c++'),'-std=c++20','-fwrapv','-O3','-Deval_reference','-DTRACK_RANDOM','-I'+str(W),'-I'+str(root/'stability'),'-I'+home+'/include',D/'probe.cc','-L'+home+'/lib','-lz','-o',W/'probe']
    subprocess.run(cmd,check=True)
    print('base,revision,exe',*(hashlib.sha256(p.read_bytes()).hexdigest() for p in (S,W/'ref.h',W/'probe')))
if __name__=='__main__':build()
