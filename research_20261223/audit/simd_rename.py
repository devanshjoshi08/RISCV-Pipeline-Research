"""Exact per-piece timing checks for freshened SIMD destinations."""
from simd_commit import *
import io
LABEL='events first different ready_diff issue_diff completion_diff fetch_diff post_diff branch_diff'.split()
def tweak(t):
    patch(t)
    p=t/'lib/uarchsim.cc';s=p.read_text()
    shutil.copy(HERE/'simd_wire.hh',p.parent/'simd_wire.hh')
    k='#include "simd_defer.hh"';s=replace_one(s,k,k+'\n#include "simd_wire.hh"')
    k='   window_audit::sample(inst->pc,'
    s=replace_one(s,k,'''   chronology::witness.see(inst->pc,predict_cycle,observed_ready,observed_issue,exec_cycle,fetch_cycle,no_miss_fetch,inst->is_last_piece,is_cond_br(inst->insn_class),br_mispred);
'''+k)
    k='   holdback::queue.report();';s=replace_one(s,k,k+'\n   chronology::witness.finish();')
    assert s.count('activity_trace<<')==4
    p.write_text(''.join(line for line in s.splitlines(True)if 'activity_trace<<' not in line))
def run(t,src,mode,compare,label,out):
    env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK='2',HOLD=str(mode),COMPARE=str(int(compare)))
    env.pop('RECORD_TIMING',None)
    p=subprocess.run([t/'probe',src],cwd=t,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError(mode,compare,p.stdout[-1800:])
    def row(key,names):
        s,=[x for x in p.stdout.splitlines()if x.startswith(key+' ')]
        return dict(zip(names,map(int,s.split()[1:]),strict=True))
    a,b,c=row('SIMD_HOLD',LABELS),row('COMPARE',LABEL),row('WINDOW_AUDIT',COLS)
    ref=next(x for x in csv.DictReader((HERE/'simd_commit.csv').open())if x['name']=='media_1_0' and x['crack']=='2'and x['mode']==str(mode))
    assert b['events']==a['uops']==int(ref['uops'])
    if label=='original':
        for k,v in {**a,**c}.items():assert int(ref[k])==v,(k,ref[k],v)
    out.writerow(dict(name=label,mode=mode,comparison=int(compare),digest=sha(src),**a,**b,**c));sys.stdout.flush()
    print(mode,label,b['different'],a['source_conflicts'],c['roi_cycles'],c['misses'],file=sys.stderr,flush=True)
    return b,c
def main():
    assert sha(HERE/'SIMD_RENAME.md')==(HERE/'simd_rename.sha256').read_text().split()[0]
    orig=ROOT/'scratch/traces/cbp/media_1_0.gz'
    ref=next(x for x in csv.DictReader((ROOT/'inputs/cbp_windows.csv').open())if x['path']==orig.name)
    assert sha(orig)==ref['gzip_sha256']
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);fresh=t/'renamed.gz'
        subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3',HERE/'simd_rename.cpp','-lz','-o',t/'rename'],check=True)
        info=subprocess.check_output([t/'rename',orig,fresh],text=True)
        (HERE/'simd_liveness.csv').write_text(info);print(info,file=sys.stderr,flush=True)
        residual=sum(int(r['conflicts'])-int(r['freshened'])for r in csv.DictReader(io.StringIO(info)))
        dest=t/'engine';build(source_root()/'large',dest,crack=True,customize=tweak)
        out=csv.DictWriter(sys.stdout,fieldnames=['name','mode','comparison','digest',*LABELS,*LABEL,*COLS],lineterminator='\n');out.writeheader()
        for m in [0,3]:
            run(dest,orig,m,False,'original',out)
            r,_=run(dest,fresh,m,True,'renamed',out)
            if m==3:assert r['different']==0
        if residual==0:
            run(dest,orig,1,False,'original',out)
            r,_=run(dest,fresh,0,True,'renamed_vs_last',out)
            assert r['different']==0
if __name__=='__main__':main()
