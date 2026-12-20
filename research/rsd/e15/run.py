"""Counterfactual experiment on one dynamic branch. Use analyze.py to audit traces."""
import sys,shutil,subprocess,os,csv,hashlib,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
if not __debug__:raise ValueError('Enable assertions')
core,base,out=[Path(x).resolve() for x in sys.argv[1:4]]
root=Path(__file__).resolve().parents[1]
resume='--resume' in sys.argv
out.mkdir(exist_ok=resume)
def simulate(job):
    h,mode=job
    corrected=int(mode!='passive')
    force=({6:1531667,10:2449778}[h] if mode=='restore' else -1)
    src=base/'r24'/f'sort_24_{h}_0'
    d=out/f'{h}_{mode}'
    if not (resume and (d/'reg.out.hex').exists()):
        d.mkdir()
        shutil.copy(src/'code.hex',d/'code.hex')
        with (d/'sim.log').open('w') as f:
            subprocess.run([core/'Processor/Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',
                f'+HBITS={h}',f'+CORRECT={corrected}',f'+FORCEAT={force}',
                '+MAX_TEST_CYCLES=9000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],
                cwd=core/'Processor/Src',stdout=f,stderr=subprocess.STDOUT,check=True)
    assert (d/'reg.out.hex').read_bytes()==(src/'reg.out.hex').read_bytes()
    log=(d/'sim.log').read_text()
    image=hashlib.sha256((d/'code.hex').read_bytes()).hexdigest()
    assert image=='0192901b44d34f1b6b7127f97070d758df2de82aed52b22ce7ce8990536dc069'
    assert all(word in log.splitlines() for word in ('Simulation result: pc_goal',f'SETTING {force} 455 0',f'PROBE bits {h} reread 0',f'CORRECT {corrected}','GATE 0','MDMODE 0 PRESET -1 -1 -1 -1'))
    assert 'Assertion failed' not in log
    selected=[x for x in log.splitlines() if x.startswith(('FETCH ','RESOLVE ','OVERRIDE ','CORRECT ','PROBE ','SETTING ','MARKER ','REQUEST ','APPLIED ','INTERSECT ','Num of ','Simulation result:','Elapsed cycles:'))]
    (out/(d.name+'.txt')).write_text('\n'.join(selected)+'\n')
    print(d.name,*(s for s in selected if s.startswith(('OVERRIDE','APPLIED','Elapsed'))),flush=True)
with ThreadPoolExecutor(int(os.environ.get('JOBS',2))) as pool:
    list(pool.map(simulate,[(h,m) for h in (6,10) for m in ('passive','correct','restore')]))
