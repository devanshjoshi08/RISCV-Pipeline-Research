"""E13 factorial test. Requires raw R0, E2 and independent holdout images."""
import argparse,csv,hashlib,re,shutil,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if not __debug__: raise SystemExit('Enable assertions')
parser=argparse.ArgumentParser()
for f in ('core','base','old','extra','out'):
    parser.add_argument(f,type=Path)
parser.add_argument('--jobs',type=int,default=4)
parser.add_argument('--resume',action='store_true')
parser.add_argument('--group',choices=['sort','old','extra','all'],default='all')
args=parser.parse_args()
proc=args.core.resolve()/'Processor'
root=Path(__file__).resolve().parents[1]
out=args.out.resolve()
out.mkdir(parents=True,exist_ok=args.resume)
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
programs={}
for group,source,art in [('old',args.old,'workloads'),('extra',args.extra,'holdout')]:
    assert (source/'reference.csv').read_bytes()==(root/art/'reference.csv').read_bytes()
    hashes={r['program']:r['hex_sha256'] for r in read(root/art/('runs.csv' if group=='old' else 'manifest.csv'))}
    for row in read(source/'reference.csv'):
        p=row['program']
        image=source/(p+'.hex')
        assert sha(image)==hashes[p] and int(row['a0'],16)==0x600d0001
        programs[p]=(group,image,int(row['instructions']),[int(x,16) for x in row['x0_through_x31'].split()]+[0x1004]+[0]*32)
s=args.base/'r24'/'sort_24_10_0'
programs['sort']=('sort',s/'code.hex',5246265,[int(x,16) for x in (s/'reg.out.hex').read_text().split()])
controls={}
for f in ('E1','E3','corrected','E8'):
    for row in read(root/'experiments'/f/'summary.csv'):
        if f=='E3' and row['predictor']=='tagged':continue
        controls[row['program'],row['predictor'],row['memory']]=row
for row in read(root/'workloads/runs.csv'):
    if row['memory']=='fixed-empty':
        controls[row['program'],'g'+row['history'],'empty']=dict(row,sha256=row['hex_sha256'])
modes={'native':0,'selective':0,'sweep':0,'empty':0,'commit':1,'wait':2,'loadtag':3,'pair':4,'pairgate':4}
directions=dict(g6=6,g10=10,tagged=10,pc=0)
def run(job):
    p,h,m=job
    group,image,n,expected=programs[p]
    d=out/f'{p}_{h}_{m}'
    gate=int(m in ('selective','pairgate'))
    frozen=int(m=='empty')
    swept=int(m=='sweep')
    if not (args.resume and (d/'reg.out.hex').exists() and (d/'sim.log').exists()):
        d.mkdir()
        shutil.copy(image,d/'code.hex')
        with (d/'sim.log').open('w') as f:
            subprocess.run([proc/'Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',
                f'+HBITS={directions[h]}',f'+TAGGED={int(h=="tagged")}',f'+GATE={gate}',
                f'+FIXEDMD={frozen}',f'+SWEEP={swept}',f'+POLICY={modes[m]}',
                '+MAX_TEST_CYCLES=15000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],
                cwd=proc/'Src',stdout=f,stderr=subprocess.STDOUT,check=True)
    log=(d/'sim.log').read_text()
    assert 'Simulation result: pc_goal' in log and 'Assertion failed' not in log,d
    assert sha(d/'code.hex')==sha(image)
    assert len(expected)==65 and [int(x,16) for x in (d/'reg.out.hex').read_text().split()]==expected,d
    for token in (f'POLICY {modes[m]}\n',f'GATE {gate}\n',f'MDMODE {frozen} PRESET -1 -1 -1 -1',
                  f'SETTING -1 455 {swept}',f'PROBE bits {directions[h]} reread 0',f'TAGSTATS {int(h=="tagged")} '):
        assert token in log,(d,token)
    def fields(word):
        return list(map(int,re.search('^'+word+r' ([0-9 ]+)$',log,re.M)[1].split()))
    stats={k:int(v) for k,v in re.findall(r'^(Num of [^:\n]+|Elapsed cycles): +([0-9]+)$',log,re.M)}
    assert stats['Num of committed RISC-V-ops']==n,(d,n,stats)
    req,wr,drop,ret=fields('TRAIN')
    loads,marked,held,edges,raw=fields('MASKS')
    assert 0<=held<=marked<=loads and held<=edges<=raw and ret<=req and drop<=req,d
    assert (wr==(ret if m=='commit' else 0 if frozen else req-drop)),(d,req,wr,drop,ret)
    assert not drop or gate
    assert not frozen or not marked
    assert m!='wait' or marked==loads
    assert modes[m]==4 or edges==raw
    assert bool(fields('ERASED')[0])==bool(swept)
    result=dict(group=group,program=p,predictor=h,memory=m,cycles=stats['Elapsed cycles'],instructions=n,
        branch_recoveries=stats['Num of branch prediction misses'],
        decode_flushes=stats['Num of branch prediction misses detected on decode'],
        memory_recoveries=stats['Num of memory dependency prediction misses'],
        requests=req,writes=wr,skips=drop,retired_requests=ret,dispatch_loads=loads,
        flagged=marked,nonempty_masks=held,edges=edges,unfiltered_edges=raw,sha256=sha(image))
    if job in controls:
        for key in ('cycles','instructions','branch_recoveries','decode_flushes','memory_recoveries','sha256'):
            assert str(result[key])==controls[job][key],(d,key,controls[job][key],result[key])
    print(d.name,result['cycles'],req,wr,ret,held,flush=True)
    return result

jobs=[(p,h,m) for p in programs if args.group in ('all',programs[p][0]) for m in modes for h in directions]
def audited(job):
    try:return run(job)
    except Exception as error:
        print('FAILED',job,repr(error),flush=True)
        return None
with ThreadPoolExecutor(args.jobs) as pool:
    results=list(pool.map(audited,jobs))
passed=[r for r in results if r]
if passed:
    with (out/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(passed[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(passed)
print('Validated',len(passed),'of',len(jobs))
assert len(passed)==len(jobs)
