"""Run E17 anchors with passive probes in a new scratch directory."""
from concurrent.futures import ThreadPoolExecutor
import csv,sys,hashlib,shutil,subprocess,re,os
from pathlib import Path
if not __debug__:raise ValueError('checks required')
root=Path(__file__).resolve().parents[1]
core,old,ext,out=[Path(x).resolve() for x in sys.argv[1:5]]
out.mkdir()
mode=sys.argv[5]
assert mode in ('hybrid','global')
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
anchors={r['program']:r for r in read(root/'e17/0/summary.csv') if (r['jump'],r['sweep'],r['predictor'])==('2','0',mode)}
def observe(p):
    r=anchors[p]
    source=old if r['group']=='old' else ext
    d=out/p
    d.mkdir()
    shutil.copy(source/(p+'.hex'),d/'code.hex')
    assert hashlib.sha256((d/'code.hex').read_bytes()).hexdigest()==r['sha256']
    proc=core/'Processor'
    with (d/'sim.log').open('w') as f:
        subprocess.run([proc/'Project/Verilator/obj_dir/VTestMain', f'+TEST_CODE={d}', '+HBITS=10','+REREAD=0','+SERVICE=1','+PROVIDER=0','+TAGGED=1','+HYBRID='+('1' if mode=='hybrid' else '3'),'+JUMP=2','+SWEEP=0','+OBSERVE','+MAX_TEST_CYCLES=3000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=proc/'Src',stdout=f,stderr=subprocess.STDOUT,check=True)
    text=(d/'sim.log').read_text()
    assert 'Simulation result: pc_goal' in text and 'Assertion failed' not in text
    assert 'Elapsed cycles: '+r['cycles'] in text
    for tag,fields in [('RETIRE_STATS','conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched'),('SERVICE_STATS','accepted serviced pending peak overflow queued provider_changed provider_skipped'),('HYBRID_STATS','updates disagreements global_correct')]:
        assert tag+' '+' '.join(r[k] for k in fields.split()) in text.splitlines(),(p,tag)
    regs=next(x['x0_through_x31'] for x in read(source/'reference.csv') if x['program']==p)
    assert [int(x,16) for x in (d/'reg.out.hex').read_text().split()]==[int(x,16) for x in regs.split()]+[0x1004]+[0]*32
    print(p, r['cycles'],r['direction_miss'],flush=True)
with ThreadPoolExecutor(int(os.getenv('JOBS',3))) as pool:
    list(pool.map(observe,sorted(anchors,key=lambda p:p not in ('ud','slre'))))
