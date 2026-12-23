from simd_commit import *
from panel import native
import struct
def attach(dest):
    p=dest/'lib/uarchsim.cc';s=p.read_text()
    for h in ('simd_defer.hh','panel_hooks.h'):shutil.copy(HERE/h,p.parent/h)
    k='#include "cbp_probe.h"';s=replace_one(s,k,k+'\n#include "simd_defer.hh"\n#include "panel_hooks.h"')
    k='   piece = (piece == UINT8_MAX) ? 0 : (piece + 1);'
    s=replace_one(s,k,k+'\n   holdback::queue.start(piece);\n   panel::fetched(piece,fetch_cycle);')
    k='   const uint64_t observed_ready=exec_cycle;'
    s=replace_one(s,k,k+'\n   holdback::queue.check(inst,RF,observed_ready);')
    k='         RF[inst->D.log_reg] = ((pred.speculate && (pred.predicted_value == inst->D.value)) ? fetch_cycle : exec_cycle);'
    s=replace_one(s,k,'''         assert(!pred.speculate);
         holdback::queue.submit(RF,inst->D.log_reg,!inst->D.is_int,exec_cycle);''')
    k='   // Update SQ byte timestamps.';s=replace_one(s,k,'   if(inst->is_last_piece)holdback::queue.publish(RF);\n'+k)
    k='   window_audit::sample(inst->pc,'
    s=replace_one(s,k,'''   if(is_cond_br(inst->insn_class))
       panel::record(inst->pc,predict_cycle,exec_cycle,_current_execute_info.taken.value(),br_mispred);
'''+k)
    k='   window_audit::report(cycle);';s=replace_one(s,k,k+'\n   holdback::queue.report();\n   panel::report(cycle);')
    assert s.count('activity_trace<<')==4
    p.write_text(''.join(x for x in s.splitlines(True)if 'activity_trace<<' not in x))
def run(d,src,m):
    env=dict(os.environ,TARGET='0',CHECKPOINTS='0',TARGET_ORACLE='0',CRACK='2',HOLD=str(m),TARGET_ORDINAL='0')
    env.pop('RECORD_TIMING',None)
    p=subprocess.run([d/'probe',src],cwd=d,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError(m,src,p.stdout[-1500:])
    def row(key,labels):
        item,=[s for s in p.stdout.splitlines() if s.startswith(key+' ')]
        return dict(zip(labels,map(int,item.split()[1:]),strict=True))
    a=row('WINDOW_AUDIT',COLS);b=row('SIMD_HOLD',LABELS);c=row('PANEL',['start','end','fired'])
    assert not c['fired'] and c['end']==a['cycles'] and c['start']==a['roi_start_fetch'] and a['instructions']==2400000
    return a,b,(d/'panel.bin').read_bytes()
fields='profile trace gzip arch direct held conflicts uops branches directMiss heldMiss added fixed changed directCycles heldCycles directCharge heldCharge directExtension heldExtension'.split()
def main():
    digests={Path(p).stem:d for d,p in (line.split() for line in (HERE/'simd_rank_protocol.sha256').read_text().splitlines())}
    assert digests['SIMD_RANK']==sha(HERE/'SIMD_RANK.md')
    out=csv.DictWriter(sys.stdout,fieldnames=fields,lineterminator='\n');out.writeheader()
    verify={}
    with tempfile.TemporaryDirectory(dir=HERE)as tmp:
        lib=Path(tmp)/'core';build(source_root()/'large',lib,crack=True,customize=attach)
        for profile in ['pip','runlts']:
            dest=Path(tmp)/profile;native(lib,profile,dest)
            for name in ['media_0_0','fp_2_0','compress_0_0','web_0_0']:
                src=ROOT/'scratch/traces/cbp'/(name+'.gz')
                assert sha(src)==digests[name]
                a,x,p=run(dest,src,0);b,y,q=run(dest,src,3)
                arch=hashlib.sha256();n=ma=mb=added=fixed=previous=0
                assert x['source_conflicts']==y['source_conflicts'] and x['uops']==y['uops']
                for r,t in zip(struct.iter_unpack('<QIIII',p),struct.iter_unpack('<QIIII',q),strict=True):
                    pc,_,_,i,a1=r;p0,_,_,j,b1=t
                    assert (pc,i,a1&1)==(p0,j,b1&1) and previous<i
                    previous=i;arch.update(struct.pack('<QIB',pc,i,a1&1))
                    if i<=400000:continue
                    n+=1;ma+=a1 in (1,2);mb+=b1 in (1,2)
                    if a1!=b1:
                        if a1 in (1,2):fixed+=1
                        else:added+=1
                assert n==a['cond']==b['cond'] and ma==a['misses'] and mb==b['misses'] and ma+added==mb+fixed
                digest=arch.hexdigest();assert verify.setdefault(name,digest)==digest
                out.writerow(dict(zip(fields,[profile,name,digests[name],digest,hashlib.sha256(p).hexdigest(),hashlib.sha256(q).hexdigest(),x['source_conflicts'],x['uops'],n,ma,mb,added,fixed,added+fixed,a['roi_cycles'],b['roi_cycles'],a['charge'],b['charge'],a['step_extension'],b['step_extension']],strict=True)))
                print(profile,name,ma,mb,a['roi_cycles'],b['roi_cycles'],file=sys.stderr,flush=True)
                sys.stdout.flush()
if __name__=='__main__':main()
