"""Independent test by withholding all SIMD RF writes until the final macro piece."""
from cbp_probe import *
import difflib
ROOT=HERE.parent
LABELS='uops roi_extra_parts source_conflicts non_simd_consumers repeated_writes shorter_late fragile summed_wait peak_wait'.split()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def patch(dest):
    p=dest/'lib/uarchsim.cc';orig=p.read_text()
    shutil.copy(HERE/'simd_defer.hh',p.parent/'simd_defer.hh')
    k='#include "cbp_probe.h"';s=replace_one(orig,k,k+'\n#include "simd_defer.hh"')
    k='   piece = (piece == UINT8_MAX) ? 0 : (piece + 1);'
    s=replace_one(s,k,k+'\n   holdback::queue.start(piece);')
    k='   const uint64_t observed_ready=exec_cycle;';s=replace_one(s,k,k+'\n   holdback::queue.check(inst,RF,observed_ready);')
    k='         RF[inst->D.log_reg] = ((pred.speculate && (pred.predicted_value == inst->D.value)) ? fetch_cycle : exec_cycle);'
    s=replace_one(s,k,'''         assert(!pred.speculate);
         holdback::queue.submit(RF,inst->D.log_reg,!inst->D.is_int,exec_cycle);''')
    k='   // Update SQ byte timestamps.';s=replace_one(s,k,'   if(inst->is_last_piece)holdback::queue.publish(RF);\n'+k)
    k='   window_audit::report(cycle);';s=replace_one(s,k,k+'\n   holdback::queue.report();')
    # Leave activity_trace intact to retain all non-experimental behavior.
    p.write_text(s)
    (HERE/'simd_commit.diff').write_text(''.join(difflib.unified_diff(orig.splitlines(True),s.splitlines(True),'probes/large/lib/uarchsim.cc','held/large/lib/uarchsim.cc')))
def one(dest,n,crack,mode,out):
    spec=next(x for x in csv.DictReader((ROOT/'inputs/cbp_windows.csv').open())if x['path']==n+'.gz')
    source=ROOT/'scratch/traces/cbp'/(n+'.gz')
    assert spec['gzip_sha256']==sha(source)
    env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK=str(crack),HOLD=str(mode))
    env.pop('RECORD_TIMING',None)
    p=subprocess.run([dest/'probe',source],cwd=dest,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
    if p.returncode:raise RuntimeError(n,crack,mode,p.stdout[-1200:])
    def row(key,labels):
        item,=[s for s in p.stdout.splitlines() if s.startswith(key+' ')]
        return dict(zip(labels,map(int,item.split()[1:]),strict=True))
    ans=row('WINDOW_AUDIT',COLS);extra=row('SIMD_HOLD',LABELS)
    assert ans['instructions']==2400000
    out.writerow(dict(name=n,crack=crack,mode=mode,gzip=sha(source),**extra,**ans))
    print(n,crack,mode,ans['roi_cycles'],ans['misses'],extra['source_conflicts'],extra['non_simd_consumers'],file=sys.stderr,flush=True)
    sys.stdout.flush()
    return ans
def main():
    assert sha(HERE/'SIMD_PROTOCOL.md')==(HERE/'simd_protocol.sha256').read_text().split()[0]
    out=csv.DictWriter(sys.stdout,fieldnames=['name','crack','mode','gzip',*LABELS,*COLS],lineterminator='\n');out.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        src=source_root()/'large';dest=Path(d)/'engine'
        print('source',sha(src/'lib/uarchsim.cc'),sha(src/'lib/trace_reader.h'),file=sys.stderr,flush=True)
        build(src,dest,crack=True,customize=patch)
        name='media_1_0'
        def pair(case,width):
            a,b=[one(dest,case,width,policy,out)for policy in (0,3)]
            return a,b
        a,b=pair(name,0)
        assert (a['roi_cycles'],a['misses'])==(394636,4278)
        if (b['roi_cycles'],b['misses'])!=(367368,4327):print('legacy differs from snapshot',file=sys.stderr)
        a,b=pair(name,2)
        for policy in [1,2]:one(dest,name,2,policy,out)
        if abs(b['roi_cycles']-a['roi_cycles'])>.01*a['roi_cycles']:
            for case in ['media_0_0','media_2_0','fp_2_0']:pair(case,2)
            pair(name,1)
if __name__=='__main__':main()
