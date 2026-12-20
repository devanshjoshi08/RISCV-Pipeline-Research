"""Test the hardware-independent tournament baseline against E12 comparators."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv,hashlib,os,re,shutil,subprocess,sys

if not __debug__: raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parents[1]
proc,old,extra,out=[Path(s).resolve() for s in sys.argv[1:5]]
proc=proc/'Processor'
resume='--resume' in sys.argv
out.mkdir(exist_ok=resume)
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
refs={}
relocated='--relocated' in sys.argv
for g,source,art,stats in [('old',old,'workloads','branch_reference'),('extra',extra,'holdout','branch_holdout')]:
    checks={r['program']:r for r in read(source/'branches.csv' if relocated else base/'e12'/(stats+'.csv'))}
    for r in read((source if relocated else base/art)/'reference.csv'):
        p=r['program']
        refs[p]=(g,source/(p+'.hex'),checks[p],r)

banks='--banks' in sys.argv
def test(arg):
    p,h,jump,sweep=arg
    group,image,stats,r=refs[p]
    d=out/(f'{p}_{h}' + (f'_{jump}_{sweep}' if banks else ''))
    hybrid={'hybrid':1,'local':2,'global':3}.get(h,0)
    tagged=int(bool(hybrid) or h=='tagged')
    saved=int(h=='tagged')
    bits={'pc':0,'g6':6}.get(h,10)
    if not resume or not (d/'reg.out.hex').exists():
        d.mkdir()
        shutil.copyfile(image,d/'code.hex')
        with (d/'sim.log').open('w') as f:
            subprocess.run([proc/'Project/Verilator/obj_dir/VTestMain', f'+TEST_CODE={d}',
                f'+HBITS={bits}',f'+REREAD={1-tagged}','+SERVICE=1',f'+PROVIDER={saved}',
                f'+TAGGED={tagged}',f'+HYBRID={hybrid}',f'+JUMP={jump}',f'+SWEEP={sweep}',
                '+MAX_TEST_CYCLES=3000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],
                cwd=proc/'Src',stdout=f,stderr=subprocess.STDOUT,check=True)
    text=(d/'sim.log').read_text()
    assert hashlib.sha256((d/'code.hex').read_bytes()).hexdigest()==stats['sha256']
    assert [int(x,16) for x in (d/'reg.out.hex').read_text().split()]==[int(x,16) for x in r['x0_through_x31'].split()]+[0x1004]+[0]*32
    for key in (f'E12 1 {saved}',f'SETTING -1 455 {sweep}',f'JUMP {jump}',f'PROBE bits {bits} reread {1-tagged}',
                f'HYBRID {hybrid}','Simulation result: pc_goal'):
        assert key in text.splitlines(),(d,key)
    def vector(key):
        return [int(v) for v in re.search('^'+key+r' ([0-9 ]+)$',text,re.M)[1].split()]
    nums={k:int(v) for k,v in re.findall(r'^(Num of [^:\n]+|Elapsed cycles): +([0-9]+)$',text,re.M)}
    record=dict(group=group,program=p,predictor=h,cycles=nums['Elapsed cycles'],
        instructions=nums['Num of committed RISC-V-ops'],branch_recoveries=nums['Num of branch prediction misses'],
        decode_flushes=nums['Num of branch prediction misses detected on decode'],
        memory_recoveries=nums['Num of memory dependency prediction misses'],sha256=stats['sha256'])
    for key,names in [('RETIRE_STATS','conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched'),
                      ('SERVICE_STATS','accepted serviced pending peak overflow queued provider_changed provider_skipped'),
                      ('HYBRID_STATS','updates disagreements global_correct')]:
        record.update(zip(names.split(),vector(key),strict=True))
    assert record['instructions']==int(r['instructions'])==int(stats['instructions'])
    assert record['conditional']==int(stats['conditional']) and record['jumps_before_goal']==int(stats['jal_before_goal'])+int(stats['jalr_before_goal'])
    assert record['unmatched']==record['overflow']==0 and record['accepted']==record['serviced']+record['pending']
    assert record['updates']==int(bool(hybrid))*record['serviced'] and record['updates']>=record['disagreements']>=record['global_correct']
    assert vector('TAGSTATS')[0]==tagged and bool(vector('ERASED')[0])==bool(sweep)
    if banks:
        record.update(jump=jump,sweep=sweep)
        if jump==0 and h in ('tagged','hybrid'):
            baseline=anchors[p,h]
            assert all(str(record[k])==v for k,v in baseline.items()),d
    print(d.name,record['cycles'],record['direction_miss'],flush=True)
    return record
grid=[(h,0,0) for h in ('hybrid','pc','g6','g10','tagged')]
if banks:
    grid=[(h,j,0) for j in (0,2) for h in ('hybrid','tagged','local','global')]
    grid+=[(h,2,0) for h in ('pc','g6','g10')]
    grid+=[(h,2,1) for h in ('hybrid','tagged')]
    anchors={(r['program'],r['predictor']):r for r in read(Path(sys.argv[sys.argv.index('--banks')+1]))}
# Preserve the original program-major order for E14/E16 and configuration-major order for E17.
jobs = ([(p,h,j,w) for h,j,w in grid for p in refs] if banks else
        [(p,h,j,w) for p in refs for h,j,w in grid])
with ThreadPoolExecutor(int(os.environ.get('JOBS',2))) as pool:
    data=list(pool.map(test,jobs))
with (out/'summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
