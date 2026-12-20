"""E10. Run full-core jump controls on the same images as E8 and E9."""
import csv, hashlib, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if not __debug__:
    raise ValueError('Enable checks')
proc, suite, layouts, output = [Path(x).resolve() for x in sys.argv[1:5]]
lanes = sys.argv[5:] == ["--lanes"]
proc = proc/'Processor'
ex = Path(__file__).parent
output.mkdir()
def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

jobs = []
if lanes:
    anchors={(int(r['pad']),r['program'],int(r['jump'])):r
             for r in read(ex/'jump.csv') if r['predictor']=='g10'}
for pad in [0,4,64,256]:
    src = layouts/f'pad{pad}' if pad else suite
    reference = {r['program']: r for r in read(src/'reference.csv')}
    control = ex/'E9'/str(pad) if pad else ex/'corrected'
    for row in read(control/'summary.csv'):
        if row['program']=='sort' or row['memory']!='native':
            continue
        for m in range(3):
            if lanes and (m==1 or row['predictor']!='g10'):
                continue
            for lane in ([0,1] if lanes else [0]):
                jobs.append((pad,src,reference[row['program']],row,m,lane))
assert len(jobs)==(80 if lanes else 240)

def simulate(job):
    pad,src,ref,old,m,lane = job
    name, predictor = old['program'], old['predictor']
    h = dict(pc=0,g6=6,g10=10,tagged=10)[predictor]
    tag = int(predictor=='tagged')
    case=output/(f'{pad}_{name}_{predictor}_{m}' + (f'_{lane}' if lanes else ''))
    case.mkdir()
    shutil.copy(src/(name+'.hex'),case/'code.hex')
    digest=hashlib.sha256((case/'code.hex').read_bytes()).hexdigest()
    assert digest==old['sha256']
    with (case/'sim.log').open('w') as f:
        subprocess.run([proc/'Project/Verilator/obj_dir/VTestMain', f'+TEST_CODE={case}',
            f'+HBITS={h}',f'+TAGGED={tag}',f'+JUMP={m}',f'+LANE={lane}','+MAX_TEST_CYCLES=3000000',
            '+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'], cwd=proc/'Src',
            stdout=f, stderr=subprocess.STDOUT, check=True)
    log=(case/'sim.log').read_text()
    assert 'Simulation result: pc_goal' in log and 'SETTING -1 455 0' in log
    assert f'JUMP {m}\n' in log and f'PROBE bits {h} reread 0' in log and f'TAGSTATS {tag} ' in log
    assert [int(x,16) for x in (case/'reg.out.hex').read_text().split()] == [
        int(x,16) for x in ref['x0_through_x31'].split()] + [0x1004]+[0]*32,case
    values={k:int(v) for k,v in re.findall(r'^(Num of [^:\n]+|Elapsed cycles): +([0-9]+)$',log,re.M)}
    result=dict(pad=pad,program=name,predictor=predictor,jump=m,
        cycles=values['Elapsed cycles'],instructions=values['Num of committed RISC-V-ops'],
        branch_recoveries=values['Num of branch prediction misses'],
        decode_flushes=values['Num of branch prediction misses detected on decode'],
        memory_recoveries=values['Num of memory dependency prediction misses'],
        icache=values['Num of I$ misses'],sha256=digest)
    assert str(result['instructions'])==old['instructions']==ref['instructions']
    if lanes:
        setting,pairs,exposed,changed = map(int,re.search(r'^LANE (\d+) (\d+) (\d+) (\d+)$',log,re.M).groups())
        assert setting==lane and pairs>=exposed>=changed>=0 and 'Assertion failed' not in log
        result.update(lane=lane,pairs=pairs,exposed=exposed,changed=changed)
        old=anchors[pad,name,m]
    if (lanes and lane==0) or (not lanes and m==0):
        for k in result.keys() & old.keys():
            assert str(result[k])==old[k], (case,k,result[k],old[k])
    print(case.name,result['cycles'],result['branch_recoveries'],result['decode_flushes'],flush=True)
    return result

with ThreadPoolExecutor(int(os.getenv('JOBS',5))) as pool:
    rows=list(pool.map(simulate,jobs))
with (output/('lane.csv' if lanes else 'jump.csv')).open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
