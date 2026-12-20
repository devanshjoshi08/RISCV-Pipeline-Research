"""Paired full-core sweeps. Usage: run.py E1|E3|E4 RSD_ROOT REPRO_DIR DEST [EMBENCH_DIR]"""
import sys, csv, hashlib, re, shutil, subprocess as sp
from pathlib import Path
import os
from concurrent.futures import ThreadPoolExecutor
if not __debug__: raise SystemExit('Enable checks')
phase=sys.argv[1]
proc,r0,out=[Path(s).resolve() for s in sys.argv[2:5]]
proc=proc/'Processor'
out.mkdir(parents=True,exist_ok=False)
assert 'Reproduced all memory controls.' in (Path(__file__).resolve().parents[1]/'logs/reproduce.log').read_text()
def read(p):
    with open(p) as f:return list(csv.DictReader(f))
def export(name,rows):
    with (out/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
refs={}
for r in read(r0/'r24/runs.csv'):
    if r['calls']=='24' and r['reread']=='0':
        d=r0/'r24'/(r['program']+'_24_'+r['history']+'_0')
        refs[r['program'],int(r['history'])]=(d/'code.hex',d/'reg.out.hex',int(r['instructions']),int(r['cycles']))
cases=[]
if phase=='E1':
    cases=[('sort',h,mode) for mode in ['at8','at12','suppress','native'] for h in [6,10]]
elif phase=='E3':
    cases=[('sort',h,m) for m in ['sweep','native'] for h in [0,6,10,99] if (h not in (6,10) or m!='native')]
elif phase=='E4':
    suite=Path(sys.argv[5]).resolve()
    for p in ['edn','matmult-int','statemate','sglib-combined','huffbench']:
        for h in (6,10):
            d=suite/f'{p}_{h}_0'
            log=(d/'sim.log').read_text()
            assert 'Simulation result: pc_goal' in log
            refvals=[int(re.search(x+r':\s*(\d+)',log).group(1)) for x in ['Num of committed RISC-V-ops','Elapsed cycles']]
            refs[p,h]=(d/'code.hex',d/'reg.out.hex',*refvals)
        cases.extend((p,h,m) for m in ('native','sweep') for h in (10,6,0,99))
else: raise ValueError(phase)
def measure(args):
    p,h,mode=args
    tag=h==99
    b=10 if tag else h
    at={'at8':1280+7*218541,'at12':1280+11*218541,'suppress':0}.get(mode,-1)
    sweep=int(mode=='sweep')
    u=f'{p}_{h}_{mode}'
    hx,regs,n,cycles=refs[p,6 if b==6 else 10]
    assert hx.read_bytes()==refs[p,10][0].read_bytes()
    d=out/u
    d.mkdir()
    shutil.copyfile(hx,d/'code.hex')
    with (d/'sim.log').open('w') as f:
        sp.run([proc/'Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',f'+HBITS={b}',f'+TAGGED={int(tag)}',f'+FORCEAT={at}',f'+SWEEP={sweep}','+MAX_TEST_CYCLES=9000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=proc/'Src',stdout=f,stderr=sp.STDOUT,check=True)
    log=(d/'sim.log').read_text()
    def value(key):
        return int(re.search(re.escape(key)+r':\s*(\d+)',log)[1])
    assert f'SETTING {at} 455 {sweep}' in log and f'PROBE bits {b} reread 0' in log
    assert 'Simulation result: pc_goal' in log and regs.read_bytes()==(d/'reg.out.hex').read_bytes(),u
    assert value('Num of committed RISC-V-ops')==n
    cyc=value('Elapsed cycles')
    if h in (6,10) and mode=='native': assert cyc==cycles,(u,cyc,cycles)
    events=[tuple(map(int,a)) for a in re.findall(r'APPLIED (\d+) (\d+) (\d+) (\d+)',log)]
    injected=[i for c,i,ix,force in events if force and ix==455]
    assert (len(injected)==1 and 0<=injected[0]-at<=1) if at>0 else not injected
    if at>=0: assert all(force for c,i,ix,force in events if ix==455)
    tg,train,hits,alloc=map(int,re.search(r'TAGSTATS (\d+) (\d+) (\d+) (\d+)',log).groups())
    assert tg==int(tag) and (not tag or (0<hits<train and alloc>0))
    erases=int(re.search(r'ERASED (\d+)',log)[1])
    assert (erases>0)==bool(sweep)
    marks=re.findall(r'MARKER (\w+) (\d+) (\d+)',log)
    if p=='sort': assert len(marks)==48
    windows=[]
    for j,(s,e) in enumerate(zip(marks[::2],marks[1::2]),1):
        assert int(s[0],16)==4104 and int(e[0],16)==4108
        if p=='sort':assert int(e[2])-int(s[2])==218535
        windows.append(dict(id=u,iteration=j,start=s[1],finish=e[1],cycles=int(e[1])-int(s[1])))
    row=dict(id=u,program=p,predictor='tagged' if tag else ('pc' if not h else 'g'+str(h)),memory=mode,cycles=cyc,instructions=n,branch_recoveries=value('Num of branch prediction misses'),decode_flushes=value('Num of branch prediction misses detected on decode'),memory_recoveries=value('Num of memory dependency prediction misses'),first_writes=' '.join(f'{ix}@{c}' for c,i,ix,force in events),injected_at=injected[0] if injected else '',erases=erases,tag_train=train,tag_hits=hits,tag_alloc=alloc,sha256=hashlib.sha256(hx.read_bytes()).hexdigest())
    summary='\n'.join(l for l in log.splitlines() if l.startswith(('PROBE','SETTING','TAGSTATS','REQUEST','APPLIED','MARKER','Num of','Simulation result','ERASED','Elapsed cycles')))
    (out/(u+'.txt')).write_text(summary+'\n')
    print(u,cyc,n,row['branch_recoveries'],flush=True)
    return row,windows
with ThreadPoolExecutor(int(os.getenv('JOBS',5))) as pool: data=list(pool.map(measure,cases))
export('summary.csv',[r for r,ws in data])
export('calls.csv',[w for r,ws in data for w in ws])
