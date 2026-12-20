"""Rebuild and verify RSD runs on selected, pre-registered grids. Scratch output only."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,hashlib,subprocess,sys,os,shutil,re,argparse
if not __debug__:raise RuntimeError('checks required')
repo=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser()
for name in ('core','out','old','extra','extended'):ap.add_argument(name,type=Path)
ap.add_argument('--cohort',default='development')
ap.add_argument('--jobs',type=int,default=5)
ap.add_argument('--grid',default='anchors')
ap.add_argument('--resume',action='store_true')
ap.add_argument('--sweep',type=int,default=0)
ap.add_argument('--single')
ap.add_argument('--force',type=int,default=-1)
ap.add_argument('--focus',type=int,default=455)
ap.add_argument('--limit',type=int,default=0)
a=ap.parse_args()
work=a.out.resolve()
work.mkdir(exist_ok=a.resume)
proc=a.core.resolve()/'Processor'
def read(f):
    with f.open() as s:return list(csv.DictReader(s))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def index(f):return {r['program']:r for r in read(f)}
refs={}
def add(d,branches):
    refs0=index(d/'reference.csv')
    b=index(branches)
    assert b.keys()==refs0.keys()
    for name,r in refs0.items():
        assert name not in refs and r['instructions']==b[name]['instructions']
        assert r['a0']=='600d0001' and int(r['corrupt_a0'],16)==0
        refs[name]=(d/(name+'.hex'),b[name],r)
if a.cohort in ('development','all'):
    for d,f in [(a.extra,'branch_holdout'),(a.old,'branch_reference')]:
        add(d,repo/'e12'/(f+'.csv'))
if a.cohort not in ('development',):
    d=a.extended if a.cohort in ('extra','all') else a.extended/a.cohort
    add(d,d/'branches.csv')
tables={'g10':0,'hybrid':0,'tagged':0,'ct':1,'gh':2,'ya':3,'cl':4,'xl':5,'cb':6,'wg':7}
grids={'anchors':['hybrid0','tagged0','g100'],
       'primary':['ct0','ct5','ct30','cl0','cl5'],
       'transfer':['ct0','ct5','ct30'],
       'controls':['ct1','ct2','ct3','ct4','ct6','ct7','cb0','xl0'],
       'alternate':['gh0','gh5','ya0','ya5','hybrid5','g105','tagged5']}
grid=grids.get(a.grid,a.grid.split(','))
anchors={(r['program'],('g10' if r['predictor']=='g10' else r['predictor'])):r for r in read(repo/'e17/0/summary.csv') if r['jump']=='2' and r['sweep']=='0'}
def task(job):
    p,model=job
    code,b,r=refs[p]
    table=next(t for t in tables if model.startswith(t))
    mode=int(model[len(table):])
    d=work/(p+'_'+model)
    saved=int(table=='tagged')
    hybrid=int(table=='hybrid')
    tagged=int(table!='g10')
    if not a.resume or not (d/'reg.out.hex').exists():
        d.mkdir()
        shutil.copyfile(code,d/'code.hex')
        with (d/'sim.log').open('w') as out:
            subprocess.run([proc/'Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',
                '+HBITS=10',f'+REREAD={1-tagged}','+SERVICE=1',f'+PROVIDER={saved}',
                f'+TAGGED={tagged}',f'+HYBRID={hybrid}','+JUMP=2',f'+SWEEP={a.sweep}',
                f'+FORCEAT={a.force}',f'+FOCUS={a.focus}',f'+TABLE={tables[table]}',f'+ENCODE={mode}',
                '+MAX_TEST_CYCLES=10000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],
                cwd=proc/'Src',stdout=out,stderr=subprocess.STDOUT,check=True)
    text=(d/'sim.log').read_text()
    lines=set(text.splitlines())
    assert sha(d/'code.hex')==b['sha256']==sha(code),(d,'image')
    assert [int(x,16) for x in (d/'reg.out.hex').read_text().split()]==[int(x,16) for x in r['x0_through_x31'].split()]+[0x1004]+[0]*32,(d,'regs')
    for key in (f'E12 1 {saved}',f'SETTING {a.force} {a.focus} {a.sweep}','JUMP 2',f'PROBE bits 10 reread {1-tagged}',
                f'HYBRID {hybrid}',f'E22 {mode} {tables[table]}','Simulation result: pc_goal'):
        assert key in lines,(d,key)
    assert 'Assertion failed' not in text
    def vector(key):return [int(v) for v in re.search('^'+key+r' ([0-9 ]+)$',text,re.M)[1].split()]
    nums={k:int(v) for k,v in re.findall(r'^(Num of [^:\n]+|Elapsed cycles): +([0-9]+)$',text,re.M)}
    rec=dict(program=p,model=table,mode=mode,sweep=a.sweep,cycles=nums['Elapsed cycles'],
        instructions=nums['Num of committed RISC-V-ops'],branch_recoveries=nums['Num of branch prediction misses'],
        decode_flushes=nums['Num of branch prediction misses detected on decode'],
        memory_recoveries=nums['Num of memory dependency prediction misses'],sha256=b['sha256'])
    for key,names in [('RETIRE_STATS','conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched'),
                      ('SERVICE_STATS','accepted serviced pending peak overflow queued provider_changed provider_skipped'),
                      ('HYBRID_STATS','updates disagreements global_correct'),('MODEL_EVENTS','reads writes')]:
        rec.update(zip(names.split(),vector(key),strict=True))
    assert rec['instructions']==int(b['instructions']) and rec['conditional']==int(b['conditional'])
    assert rec['jumps_before_goal']==int(b['jal_before_goal'])+int(b['jalr_before_goal'])
    assert rec['unmatched']==rec['overflow']==0 and rec['accepted']==rec['serviced']+rec['pending']
    assert rec['updates']==hybrid*rec['serviced'] and vector('TAGSTATS')[0]==tagged
    assert rec['writes']==int(tables[table]!=0)*rec['serviced'] and bool(rec['reads'])==bool(tables[table])
    if mode==0 and a.sweep==0 and a.force==-1 and (p,table) in anchors:
        for key,exp in anchors[p,table].items():
            if key in rec: assert str(rec[key])==exp,(p,table,key,exp,rec[key])
    print(p,model,rec['cycles'],rec['direction_miss'],flush=True)
    return rec
jobs=[(p,m) for p in refs for m in grid if a.single in (None,p)]
assert jobs

with ThreadPoolExecutor(a.jobs) as pool:
    records=list(pool.map(task,jobs[:a.limit or None]))
with (work/'summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
    w.writeheader();w.writerows(records)
