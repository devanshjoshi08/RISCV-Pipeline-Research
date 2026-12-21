"""Reconstruct all policy arms from raw archives and replay every new decision."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import re
import sys

from smoke import GRID, HERE, TC, probes
sys.path.insert(0,str(TC/'admission'))
import audit as original
from audit import verify, records
if not __debug__:
    raise RuntimeError('Assertions required')
original.extend()
GROUPS = ('dev','eight','new','transfer')
CASES = [p for group in GROUPS for p in original.sets[group]]
EXPECTED = verify.jobs(CASES, GRID)
assert len(CASES)==len(set(CASES))==45
PAPER = TC/'admission/memory'
E29 = TC.parent/'e29'
MDP = '28eca504cf9c5d4dd96c4f728655ed095d7b6e2a25a1697d5c0f474a6a43c862'
PLAN = '42b2783222004a2300c1dadfbd087ef0a48394d9fe66175f94bb42385a177ece'

def table(path, rows, save):
    if save:
        with path.open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    for observed, ref in zip(verify.read_csv(path),rows,strict=True):
        verify.same(observed,{k:str(v) for k,v in ref.items()},path.name)

def metrics(log, tag, width):
    # All event records follow the first E22 header. Splitting on the prefix
    # avoids tokenizing the thousands of startup cycles for each counter.
    fields=[line.partition(b'\n')[0].split() for line in log.split(b'\n'+tag+b' ')[1:]]
    assert all(len(r)==width and all(x.isdigit() for x in r) for r in fields)
    return [tuple(map(int,r)) for r in fields]

def parse(job, files, policy, legacy=False):
    log=files[-1]
    rotate=int(policy=='rotate')
    setting=b'SETTING -1 455 '+str(rotate).encode()
    assert re.findall(rb'^SETTING .*$',log,re.M)==[setting]
    [(erased,)]=metrics(log,b'ERASED',1)
    assert bool(erased)==bool(rotate)
    clean=re.sub(rb'^(?:CONFIRM|RECENT|REQUESTS) .*\n',b'',log,flags=re.M)
    files[-1]=clean.replace(setting,b'SETTING -1 455 0').replace(f'ERASED {erased}'.encode(),b'ERASED 0')
    row,digest,_=verify.parse(job,files,original.refs,False,legacy=legacy)
    row['sweep']=str(rotate)
    return row,digest,erased

def controls():
    # Use the same binary references even for historical controls.
    out={'native':{},'rotate':{}}
    def accept(row, files, policy, legacy=False, transfer=False):
        job=verify.key(row)
        if job not in EXPECTED: return
        assert job not in out[policy]
        if transfer:
            files[-1],count=re.subn(rb'^EXIT_TRAIN 0 '+row['writes'].encode()+rb' 0 0 0\n',b'',files[-1],flags=re.M)
            assert count==1
        log=files[-1]
        assert not re.search(rb'^(?:CONFIRM|RECENT|REQUESTS) ',log,re.M)
        parsed,digest,erased=parse(job,files,policy,legacy)
        verify.same({k:row[k] for k in parsed},parsed,job)
        requests=metrics(log,b'REQUEST',3)
        assert metrics(log,b'APPLIED',4)==[(*r,0) for r in requests]
        assert len(requests)<=40 and all(0<=r[2]<1024 for r in requests)
        if 'erased' in row: assert int(row['erased'])==erased
        out[policy][job]=parsed,digest,requests

    for group in GROUPS[:-1]:
        for name in (group,'extra_'+group):
            with verify.archive(TC/'run'/(name+'.tar.xz')) as load:
                for row in verify.read_csv(TC/'run'/(name+'.csv')):
                    accept(row,load(verify.key(row)),'native')
    with verify.archive(TC/'admission/train_0_transfer.tar.xz') as load:
        for row in verify.read_csv(TC/'admission/transfer.csv'):
            if row['policy']=='ordinary':
                accept(row,load(verify.key(row)),'native',transfer=True)
    rotation=iter(verify.read_csv(PAPER/'rotate.csv'))
    for name in ('transfer','new','dev','eight'):
        grid=GRID if name in ('transfer','new') else ['ct38','cl38']
        with verify.archive(PAPER/('rotate_'+name+'.tar.xz')) as load:
            for job in verify.jobs(original.sets[name],grid):
                row=next(rotation)
                assert verify.key(row)==job
                accept(row,load(job),'rotate')
    assert not list(rotation)
    with verify.archive(E29/'records.tar.xz') as load:
        for group in records.stages[29].split():
            for row in verify.read_csv(E29/(group+'.csv')):
                files=load(group+'/'+verify.key(row))
                if group.startswith('clear'):
                    accept(row,files,'rotate',legacy=True)
    assert all(set(group)==set(EXPECTED) for group in out.values())
    return out

def replay(job, files, policy, baseline):
    log=files[-1]
    confirm=int(policy=='confirm')
    assert metrics(log,b'CONFIRM',1)==[(confirm,)]
    row,digest,erased=parse(job,files,policy)
    requests=metrics(log,b'RECENT',5)
    assert metrics(log,b'REQUESTS',1)==[(len(requests),)]
    assert metrics(log,b'REQUEST',3)==[r[:3] for r in requests[:40]]
    assert metrics(log,b'APPLIED',4)==[(*r[:3],0) for r in requests[:40] if r[4]]
    previous,committed=0,0
    unique=set()
    learned=set()
    ages=Counter()
    timeline=[]
    logidx=[]
    for cycle,n,index,hit,applied in requests:
        assert previous<cycle<=int(row['cycles']) and committed<=n<=int(row['instructions'])
        assert 0<=index<1024
        age=next((i for i,x in enumerate(reversed(logidx[-4:]),1) if index==x),0)
        assert hit==int(age>0 and policy!='rotate')
        assert applied==int(not confirm or age>0)
        if row['program']=='gsm_dec':
            timeline.append(dict(policy=policy,job=job,cycle=cycle,retired=n,index=index,
                                 match=hit,applied=applied))
        if applied: learned.add(index)
        ages[age]+=1
        logidx.append(index)
        unique.add(index)
        previous,committed=cycle,n
    if confirm:
        # Post hoc examples in the report. These two cases have complete native traces.
        if job in ('matmult-int_ct30','matmult-int_ct38'):
            assert baseline['native'][job][2]==[(72817,64681,454)]
            assert requests==[(72817,64681,454,0,0)]
        if job=='bitonic_cl30':
            assert baseline['native'][job][2]==[(34287,22846,492),(56626,40858,509)]
            assert requests==[(34287,22846,492,0,0),(35716,23856,492,1,1)]
    if policy=='rotate':
        assert erased==int(row['cycles'])//64-sum(r[0]%64==0 for r in requests)
    if not confirm or not baseline['native'][job][2]:
        ref,old,old_events=baseline[policy if not confirm else 'native'][job]
        verify.same(row,ref,job)
        assert digest==old and old_events==[r[:3] for r in requests[:40]],job
    if not requests:
        assert not baseline['native'][job][2]
    detail=dict(policy=policy,job=job,requests=len(requests),writes=sum(r[4] for r in requests),
                requested_indices=len(unique),written_indices=len(learned),erased=erased,
                **{'distance_'+str(i):ages[i] if policy!='rotate' else '' for i in range(1,5)})
    return row,detail,timeline

def groups():
    # Probe confirmation rows reappear verbatim in the complete grid.
    for name,policy,jobs in probes():
        if policy!='confirm': yield name,policy,jobs
    for group in GROUPS:
        yield group,'confirm',verify.jobs(original.sets[group],GRID)

def scratch_jobs(source):
    mdp=source/'core/Processor/Src/Scheduler/MemoryDependencyPredictor.sv'
    assert records.digest(mdp)==MDP
    assert mdp.read_bytes().endswith((HERE/'recent.sv').read_bytes())
    tasks={}
    for name,_,jobs in groups():
        rows=verify.read_csv(source/name/'summary.csv')
        assert list(map(verify.key,rows))==jobs
        assert len(jobs)==len(list((source/name).glob('*/sim.log')))
        tasks.update((name+'/'+verify.key(row),row) for row in rows)
    for name,policy,jobs in probes():
        if policy!='confirm': continue
        group='dev' if 'depthconv' in name else 'transfer'
        rows=verify.read_csv(source/name/'summary.csv')
        assert list(map(verify.key,rows))==jobs
        for job,row in zip(jobs,rows,strict=True):
            assert row==tasks[group+'/'+job]
            for f in ('code.hex',*verify.FILES[1:]):
                assert (source/name/job/f).read_bytes()==(source/group/job/f).read_bytes()
    assert len(tasks)==196
    return tasks

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--record',type=Path,help='Create new archive and tables once')
    mode.add_argument('--replay',type=Path,help='Check scratch data against archived observations')
    args=parser.parse_args()
    assert records.digest(HERE/'PLAN.md')==PLAN
    source=args.record or args.replay
    if source: tasks=scratch_jobs(source)
    archive=HERE/'memory.tar.xz'
    if args.record: records.make(archive,tasks,source)
    baseline=controls()
    print('Checked 180 native and 180 rotating jobs from their original archives.',flush=True)
    outcomes=dict(native={j:k[0] for j,k in baseline['native'].items()},
                  rotate={j:k[0] for j,k in baseline['rotate'].items()},confirm={})
    events,gsm=[],[]
    with verify.archive(archive) as load:
        for name,policy,jobs in groups():
            for job in jobs:
                key=name+'/'+job
                files=load(key)
                if args.replay:
                    folder=source/name/job
                    assert files[0]==(records.digest(folder/'code.hex')+'  code.hex\n').encode()
                    for filename,data in zip(verify.FILES[1:],files[1:],strict=True):
                        fresh=(folder/filename).read_bytes()
                        if filename=='sim.log':
                            fresh=re.sub(rb'^- .*\n',b'',fresh,flags=re.M)
                            data=re.sub(rb'^- .*\n',b'',data,flags=re.M)
                        assert fresh==data,(key,filename)
                row,detail,timeline=replay(job,files,policy,baseline)
                if source: verify.same(row,tasks[key],key)
                if policy=='confirm': outcomes[policy][job]=row
                events.append(detail)
                gsm.extend(timeline)
    rows=[dict(policy=p,**data[j]) for p,data in outcomes.items() for j in EXPECTED]
    assert len(rows)==540 and len(events)==196
    table(HERE/'results.csv',rows,args.record)
    table(HERE/'decisions.csv',events,args.record)
    table(HERE/'gsm.csv',gsm,args.record)
    tests=[r for r in events if r['policy']=='confirm']
    print('Verified 16 matched control replays and 180 confirmation jobs.',
          sum(r['requests'] for r in tests),'requests,',sum(r['writes'] for r in tests),'writes,',
          sum(not r['requests'] for r in tests),'no-request matches.')

if __name__=='__main__': main()
