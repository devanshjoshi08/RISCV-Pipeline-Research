"""Paired full-core sweeps. Usage: run.py E1|E3|E4|E5|E6|corrected|E8|E9 RSD_ROOT REPRO_DIR DEST [EMBENCH_DIR]"""
import sys, csv, hashlib, re, shutil, subprocess as sp
from pathlib import Path
import os
from concurrent.futures import ThreadPoolExecutor
if not __debug__: raise SystemExit('Enable checks')
phase=sys.argv[1]
proc,r0,out=[Path(s).resolve() for s in sys.argv[2:5]]
proc=proc/'Processor'
resume='--resume' in sys.argv
out.mkdir(parents=True,exist_ok=resume)
# Verify the actual reproduction directory, independent of archived logs.
archive=Path(__file__).resolve().parents[1]/'preliminary'
for name in ('r8/runs.csv','r8/windows.csv','r24/runs.csv','r24/windows.csv','memory.csv','memory-windows.csv'):
    assert (archive/name).read_bytes()==(r0/('md' if name.startswith('memory') else '')/name).read_bytes(),name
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
elif phase=='E6':
    cases=[('sort',h,mode) for mode in ('early','late') for h in [6,10]]
elif phase=='E3':
    cases=[('sort',h,m) for m in ['sweep','native'] for h in [0,6,10,99] if (h not in (6,10) or m!='native')]
elif phase=='E5':
    seeds=Path(sys.argv[5]).resolve()
    for row in read(seeds/'seeds.csv'):
        key=row['seed']
        for h in [6,10]:
            refs[key,h]=(seeds/(key+'.hex'),seeds/(key+'.regs'),int(row['instructions']),None)
            for m in ('native','sweep'):
                cases.append((key,h,m))
elif phase=='E9':
    suite=Path(sys.argv[5]).resolve()
    for r in read(suite/'reference.csv'):
        p=r['program']
        regs=suite/(p+'.regs')
        regs.write_text('\n'.join(r['x0_through_x31'].split()+['00001004'])+'\n')
        for h in (6,10):
            refs[p,h]=(suite/(p+'.hex'),regs,int(r['instructions']),None)
        cases.extend((p,h,m) for m in ('native','selective') for h in (0,6,10,99) if h or m=='native')
elif phase in ('E4','corrected','E8'):
    if phase=='corrected':
        cases.extend(('sort',99,m) for m in ('native','sweep'))
    suite=Path(sys.argv[5]).resolve()
    for p in ['edn','matmult-int','statemate','sglib-combined','huffbench']:
        for h in (6,10):
            d=suite/f'{p}_{h}_0'
            log=(d/'sim.log').read_text()
            assert 'Simulation result: pc_goal' in log
            refvals=[int(re.search(x+r':\s*(\d+)',log).group(1)) for x in ['Num of committed RISC-V-ops','Elapsed cycles']]
            refs[p,h]=(d/'code.hex',d/'reg.out.hex',*refvals)
        cases.extend((p,h,m) for m in ('native','sweep') for h in (10,6,0,99))
    if phase=='E8':
        cases=[(p,h,m) for p in ('sort','edn','matmult-int','statemate','sglib-combined','huffbench')
               for m in ('selective','blind','native') for h in (6,10,99)]
else: raise ValueError(phase)
def measure(args):
    p,h,mode=args
    gate={"selective":1,"blind":2}.get(mode,0)
    tag=h==99
    b=10 if tag else h
    at={'at8':1280+7*218541,'at12':1280+11*218541,'suppress':0,'early':1531667,'late':2449778}.get(mode,-1)
    sweep=int(mode=='sweep')
    u=f'{p}_{h}_{mode}'
    hx,regs,n,cycles=refs[p,6 if b==6 else 10]
    assert hx.read_bytes()==refs[p,10][0].read_bytes()
    d=out/u
    if resume and d.is_dir():
        assert (d/'code.hex').read_bytes()==hx.read_bytes(),u
    else:
        d.mkdir()
        shutil.copyfile(hx,d/'code.hex')
        with (d/'sim.log').open('w') as f:
            sp.run([proc/'Project/Verilator/obj_dir/VTestMain',f'+TEST_CODE={d}',f'+HBITS={b}',f'+TAGGED={int(tag)}',f'+GATE={gate}',f'+FORCEAT={at}',f'+SWEEP={sweep}','+MAX_TEST_CYCLES=9000000','+MAX_NO_COMMIT_CYCLES=5000','+ENABLE_PC_GOAL=1'],cwd=proc/'Src',stdout=f,stderr=sp.STDOUT,check=True)
    log=(d/'sim.log').read_text()
    def value(key):
        return int(re.search(re.escape(key)+r':\s*(\d+)',log)[1])
    assert f'SETTING {at} 455 {sweep}' in log and f'PROBE bits {b} reread 0' in log
    assert 'Simulation result: pc_goal' in log,u
    actual=(d/'reg.out.hex').read_bytes().splitlines()
    expected=regs.read_bytes().splitlines()
    if phase in ('E5','E9'):
        # Unicorn reference covers GPRs and PC. RSD also dumps unused FP registers.
        assert len(expected)==33 and len(actual)==65
        assert [int(x,16) for x in actual[:33]]==[int(x,16) for x in expected] and all(int(x,16)==0 for x in actual[33:]),u
    else:
        assert actual==expected,u
    assert value('Num of committed RISC-V-ops')==n
    cyc=value('Elapsed cycles')
    if cycles is not None and h in (6,10) and mode=='native': assert cyc==cycles,(u,cyc,cycles)
    events=[tuple(map(int,a)) for a in re.findall(r'APPLIED (\d+) (\d+) (\d+) (\d+)',log)]
    injected=[i for c,i,ix,force in events if force and ix==455]
    assert (len(injected)==1 and 0<=injected[0]-at<=1) if at>0 else not injected
    if at>=0: assert all(force for c,i,ix,force in events if ix==455)
    tg,train,hits,alloc=map(int,re.search(r'TAGSTATS (\d+) (\d+) (\d+) (\d+)',log).groups())
    assert tg==int(tag) and (not tag or (0<hits<train and alloc>0))
    erases=int(re.search(r'ERASED (\d+)',log)[1])
    assert (erases>0)==bool(sweep)
    marks=re.findall(r'MARKER (\w+) (\d+) (\d+)',log)
    if p=='sort' or phase=='E5': assert len(marks)==48
    windows=[]
    for j,(s,e) in enumerate(zip(marks[::2],marks[1::2]),1):
        assert int(s[0],16)==4104 and int(e[0],16)==4108
        if p=='sort':assert int(e[2])-int(s[2])==218535
        windows.append(dict(id=u,iteration=j,start=s[1],finish=e[1],cycles=int(e[1])-int(s[1])))
    row=dict(id=u,program=p,predictor='tagged' if tag else ('pc' if not h else 'g'+str(h)),memory=mode,cycles=cyc,instructions=n,branch_recoveries=value('Num of branch prediction misses'),decode_flushes=value('Num of branch prediction misses detected on decode'),memory_recoveries=value('Num of memory dependency prediction misses'),first_writes=' '.join(f'{ix}@{c}' for c,i,ix,force in events),injected_at=injected[0] if injected else '',erases=erases,tag_train=train,tag_hits=hits,tag_alloc=alloc,sha256=hashlib.sha256(hx.read_bytes()).hexdigest())
    if phase in ('E8','E9'):
        assert f'GATE {gate}\n' in log
        meetings=[list(map(int,l.split()[1:])) for l in log.splitlines() if l.startswith('INTERSECT ')]
        for tick,index,ptr,head,tail,full,skipped in meetings:
            flushed=bool(full) or (ptr-head)%64 < (tail-head)%64
            assert bool(skipped)==(gate==2 or (gate==1 and flushed))
            if skipped: assert all(c!=tick for c,_,_,_ in events)
        row.update(intersections=len(meetings),skips=sum(l[-1] for l in meetings))
    summary='\n'.join(l for l in log.splitlines() if l.startswith(('GATE','INTERSECT','PROBE','SETTING','TAGSTATS','REQUEST','APPLIED','MARKER','Num of','Simulation result','ERASED','Elapsed cycles')))
    (out/(u+'.txt')).write_text(summary+'\n')
    print(u,cyc,n,row['branch_recoveries'],flush=True)
    return row,windows
with ThreadPoolExecutor(int(os.getenv('JOBS',5))) as pool: data=list(pool.map(measure,cases))
export('summary.csv',[r for r,ws in data])
export('calls.csv',[w for r,ws in data for w in ws])
